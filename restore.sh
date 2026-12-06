#!/usr/bin/env bash
# Put back the look saved by backup.sh (apply-mac.sh makes one every time), live.
#   restore.sh BACKUP_DIR             do it
#   restore.sh BACKUP_DIR --dry-run   only print what would happen
#
# How a Plasma 6 global theme is applied: it writes its choices into ~/.config/kdedefaults/ and
# REMOVES personal overrides equal to them (cursor, splash, decoration), and writes the colours
# into kdeglobals. So this script:
#   1. re-applies colours, icons, Plasma style and cursor with KDE's own tools (running apps update),
#   2. copies kdedefaults/ back,
#   3. sets every tracked key exactly as backed up; keys that were absent are removed as lines
#      (kwriteconfig6 --delete would write key[$d], masking kdedefaults),
#   4. puts the panels and wallpaper back (plasmashell stopped meanwhile),
#   5. compares the touched files with the backup,
#   6. copies back GTK settings KDE did not regenerate.
set -uo pipefail
B="${1:?usage: restore.sh BACKUP_DIR [--dry-run]}"
B="$(cd "$B" && pwd)"
[[ -d $B/config ]] || { echo "$B is not a backup made by backup.sh" >&2; exit 1; }
C="${XDG_CONFIG_HOME:-$HOME/.config}"
DRY=0; [[ ${2:-} == --dry-run ]] && DRY=1

run() { echo "+ $*"; (( DRY )) || "$@" || echo "  (exit $? - continuing)"; }

# the backed-up EFFECTIVE value: the personal file if it sets the key, else the defaults layer
value() {  # file group key
    local v
    v="$(kreadconfig6 --file "$B/config/$1" --group "$2" --key "$3" 2>/dev/null)"
    [[ -n $v ]] || v="$(kreadconfig6 --file "$B/config/kdedefaults/$1" --group "$2" --key "$3" 2>/dev/null)"
    printf '%s' "$v"
}

# file|group|key
TRACKED=(
  "kdeglobals|General|ColorScheme"
  "kdeglobals|KDE|LookAndFeelPackage"
  "kdeglobals|KDE|widgetStyle"
  "kdeglobals|KDE|AutomaticLookAndFeel"
  "kdeglobals|Icons|Theme"
  "kcminputrc|Mouse|cursorTheme"
  "kcminputrc|Mouse|cursorSize"
  "ksplashrc|KSplash|Theme"
  "ksplashrc|KSplash|Engine"
  "kwinrc|org.kde.kdecoration2|library"
  "kwinrc|org.kde.kdecoration2|theme"
  "kwinrc|org.kde.kdecoration2|BorderSize"
  "kwinrc|org.kde.kdecoration2|NoPlugin"
  "kwinrc|org.kde.kdecoration2|ButtonsOnLeft"
  "kwinrc|org.kde.kdecoration2|ButtonsOnRight"
  "kdeglobals|General|font"
  "kdeglobals|General|menuFont"
  "kdeglobals|General|toolBarFont"
  "kdeglobals|General|smallestReadableFont"
  "kdeglobals|WM|activeFont"
  "kwinrc|WindowSwitcher|LayoutName"
  "kwinrc|DesktopSwitcher|LayoutName"
  "plasmarc|Theme|name"
)

# The tools first: they skip anything that already matches the EFFECTIVE value, so restoring
# kdedefaults/ first would make the old scheme look "already set".
echo "== 1. re-apply each part live"
scheme="$(value kdeglobals General ColorScheme)"
icons="$(value kdeglobals Icons Theme)"
style="$(value plasmarc Theme name)"
cursor="$(value kcminputrc Mouse cursorTheme)"
changeicons=""
for p in /usr/lib/plasma-changeicons /usr/libexec/plasma-changeicons /usr/lib/*/libexec/plasma-changeicons; do
    [[ -x $p ]] && { changeicons="$p"; break; }
done
[[ -n $scheme ]] && run plasma-apply-colorscheme "$scheme"
# plasma-changeicons applies whatever it is given, so only ever a theme name from the backup
[[ -n $icons && -n $changeicons ]] && run "$changeicons" "$icons"
[[ -n $style ]] && run plasma-apply-desktoptheme "$style"
[[ -n $cursor ]] && run plasma-apply-cursortheme "$cursor"
[[ -e $B/config/darklyrc ]] && run cp -p "$B/config/darklyrc" "$C/darklyrc"

echo "== 2. defaults layer"
[[ -d $B/config/kdedefaults ]] && run cp -a "$B/config/kdedefaults/." "$C/kdedefaults/"

echo "== 3. tracked keys back to their backed-up values"
python3 -I - "$B/config" "$C" "$DRY" "${TRACKED[@]}" <<'PY'
import os, re, subprocess, sys
backup, live, dry, *tracked = sys.argv[1:]
dry = dry == "1"

# Keys absent in the backup are removed as lines, which notifies nobody. For these, first write
# KDE's default WITH --notify so KWin and the gtkconfig module (GTK apps: button layout, font)
# resync, then strip the line so the file matches the backup. Effective value: the same default.
FONT = "Noto Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1,,0,0"
NOTIFY_DEFAULTS = {
    ("kwinrc", "org.kde.kdecoration2", "ButtonsOnLeft"): "M",
    ("kwinrc", "org.kde.kdecoration2", "ButtonsOnRight"): "IAX",
    ("kdeglobals", "General", "font"): FONT,
    ("kdeglobals", "General", "menuFont"): FONT,
    ("kdeglobals", "General", "toolBarFont"): FONT,
    ("kdeglobals", "General", "smallestReadableFont"): FONT.replace(",10,", ",8,"),
    ("kdeglobals", "WM", "activeFont"): FONT,
}

def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().split("\n")
    except FileNotFoundError:
        return []

def find(lines, group, key):
    """Index of the key line inside [group], or None."""
    header = f"[{group}]"
    inside = False
    for i, line in enumerate(lines):
        if line.startswith("["):
            inside = line == header
        elif inside and re.match(rf"^{re.escape(key)}(\[[^\]]*\])*=", line):
            return i
    return None

def remove(path, group, key):
    lines = read(path)
    i = find(lines, group, key)
    if i is None:
        return False
    del lines[i]
    # drop the group if it is now empty
    h = max(j for j in range(i) if lines[j].startswith("["))
    end = next((j for j in range(h + 1, len(lines)) if lines[j].startswith("[")), len(lines))
    if all(not l.strip() for l in lines[h + 1:end]):
        start = h - 1 if h > 0 and not lines[h - 1].strip() else h
        del lines[start:end if start == h else end - 1]
        if start == 0:
            while lines and not lines[0].strip():
                del lines[0]
    tmp = path + ".restore-tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    os.replace(tmp, path)
    return True

for spec in tracked:
    fname, group, key = spec.split("|")
    blines = read(os.path.join(backup, fname))
    bi = find(blines, group, key)
    lpath = os.path.join(live, fname)
    if bi is not None:
        value = blines[bi].split("=", 1)[1]
        cmd = ["kwriteconfig6", "--file", fname, "--notify", "--group", group, "--key", key, value]
        print("+ " + " ".join(cmd))
        if not dry:
            subprocess.run(cmd, check=False)
    elif find(read(lpath), group, key) is not None:
        default = NOTIFY_DEFAULTS.get((fname, group, key))
        if default is not None:
            cmd = ["kwriteconfig6", "--file", fname, "--notify", "--group", group, "--key", key, default]
            print("+ " + " ".join(cmd) + "   (resync, then strip)")
            if not dry:
                subprocess.run(cmd, check=False)
        print(f"+ remove {fname} [{group}] {key}")
        if not dry:
            remove(lpath, group, key)
PY

echo "== 4. tell the session"
run dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:2 int32:0
run dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:1 int32:0
run qdbus6 org.kde.KWin /KWin reconfigure

echo "== 4b. panels and wallpaper (both live in plasmashell's own files)"
# plasmashell rewrites these files on exit, so it must be stopped before copying. With a test
# XDG_CONFIG_HOME the files are only copied, nothing is restarted.
PANEL_FILES=(plasma-org.kde.plasma.desktop-appletsrc plasmashellrc)
changed=0
for f in "${PANEL_FILES[@]}"; do [[ -e $B/config/$f ]] && ! cmp -s "$B/config/$f" "$C/$f" && changed=1; done
if (( changed )); then
    if [[ $C == "$HOME/.config" ]]; then
        run systemctl --user stop plasma-plasmashell.service
        for f in "${PANEL_FILES[@]}"; do [[ -e $B/config/$f ]] && run cp -p "$B/config/$f" "$C/$f"; done
        run systemctl --user start plasma-plasmashell.service
    else
        for f in "${PANEL_FILES[@]}"; do [[ -e $B/config/$f ]] && run cp -p "$B/config/$f" "$C/$f"; done
    fi
else
    echo "  panels and wallpaper already as backed up"
fi

echo "== 5. compare with the backup"
(( DRY )) && exit 0
bad=0
for f in kdeglobals kcminputrc ksplashrc kwinrc plasmarc darklyrc kdedefaults/kdeglobals \
         kdedefaults/kcminputrc kdedefaults/ksplashrc kdedefaults/kwinrc kdedefaults/plasmarc \
         kdedefaults/package "${PANEL_FILES[@]}"; do
    if [[ -e $B/config/$f ]]; then
        if cmp -s "$B/config/$f" "$C/$f"; then echo "  same as backup: $f"
        else echo "  DIFFERS: $f"; diff "$B/config/$f" "$C/$f" | head -20; bad=1; fi
    fi
done
(( bad )) && echo "Some files differ (a setting changed after the backup, or see above). The theme parts are restored."

echo "== 6. GTK side"
# KDE's gtkconfig module regenerates these from the colours when it hears the change; anything
# still different after it ran is copied back.
[[ $C == "$HOME/.config" ]] && sleep 3
gtk_bad=0
for d in gtk-3.0 gtk-4.0 xsettingsd; do
    [[ -d $B/config/$d ]] || continue
    while IFS= read -r -d '' f; do
        rel="${f#"$B/config/"}"
        if ! cmp -s "$f" "$C/$rel"; then
            gtk_bad=$((gtk_bad + 1))
            mkdir -p "$(dirname "$C/$rel")"
            cp -p "$f" "$C/$rel"
        fi
    done < <(find "$B/config/$d" -type f -print0)
done
echo "  GTK files copied back from the backup: $gtk_bad"
exit 0
