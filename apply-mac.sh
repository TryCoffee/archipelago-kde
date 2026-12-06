#!/usr/bin/env bash
# Apply one of the macOS-style setups to the running Plasma 6 session.
#   usage: apply-mac.sh harbor|archipelago
# Sets the global theme (colours, style, icons, window decoration), the window buttons (Harbor left,
# Archipelago right), Inter as the UI font, replaces ALL current panels with the theme's top bar
# (Harbor also gets a dock panel; Archipelago's dock is Pier, a separate project), sets the wallpaper
# (Archipelago: the animated local.archipelago.flow) and restarts plasmashell.
# Everything it changes is backed up first (backup.sh); the restore command is printed.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
case "${1:-}" in
    # window buttons: KWin letters, X close, I minimise, A maximise
    harbor)      LNF=local.harbor.desktop;      BAR=local.harbor.menubar;      WP=Harbor
                 WP_PLUGIN="";                     DOCK_DEFAULT=local.harbor.dock; BTN_LEFT=XIA; BTN_RIGHT="" ;;
    archipelago) LNF=local.archipelago.desktop; BAR=local.archipelago.menubar; WP=Archipelago
                 WP_PLUGIN=local.archipelago.flow; DOCK_DEFAULT=none;            BTN_LEFT="";  BTN_RIGHT=IAX ;;
    *) echo "usage: $0 harbor|archipelago" >&2; exit 2 ;;
esac
DOCK="${DOCK:-$DOCK_DEFAULT}"              # the dock layout template to load, or none
data="${XDG_DATA_HOME:-$HOME/.local/share}"
plasma-apply-lookandfeel --list | grep -qx "$LNF" || { echo "$LNF not installed: run ./build.py and ./install.sh" >&2; exit 1; }
need=("wallpapers/$WP" "plasma/layout-templates/$BAR")
[[ $DOCK == none ]] || need+=("plasma/layout-templates/$DOCK")
[[ -z $WP_PLUGIN ]] || need+=("plasma/wallpapers/$WP_PLUGIN")
for d in "${need[@]}"; do
    [[ -d $data/$d ]] || { echo "$d not installed: run ./install.sh" >&2; exit 1; }
done

echo "== 0. back up what this changes"
backup="$("$here/backup.sh" | tail -n 1)"
echo "   saved in $backup"

echo "== 1. global theme"
plasma-apply-lookandfeel -a "$LNF"

echo "== 2. window buttons (a global theme cannot set these): left='$BTN_LEFT' right='$BTN_RIGHT'"
# --notify: KDE's gtkconfig module copies the layout to GTK apps (browsers draw their own buttons
# from it) only when it hears about the change
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft --notify "$BTN_LEFT"
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight --notify "$BTN_RIGHT"

echo "== 3. UI font: Inter (monospace font unchanged)"
REG="Inter,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1,,0,0"
for k in font menuFont toolBarFont; do
    kwriteconfig6 --file kdeglobals --group General --key "$k" --notify "$REG"
done
kwriteconfig6 --file kdeglobals --group General --key smallestReadableFont --notify "Inter,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1,,0,0"
kwriteconfig6 --file kdeglobals --group WM --key activeFont --notify "Inter,10,-1,5,600,0,0,0,0,0,0,0,0,0,0,1,,0,0"

echo "== 4. tell the session"
qdbus6 org.kde.KWin /KWin reconfigure
dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:1 int32:0

echo "== 5. top bar + dock (replaces the current panels)"
dockjs=""
[[ $DOCK == none ]] || dockjs="loadTemplate(\"$DOCK\");"
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
panels().forEach(function (p) { p.remove(); });
loadTemplate("'"$BAR"'");
'"$dockjs"'
'

if [[ $BAR == local.archipelago.menubar ]]; then
    # The template reads gpu0. KDE's stats service lists GPUs by PCI address, including cards handed
    # to a VM (they read 0), so use the first GPU that reports a temperature.
    gpu="$(python3 - <<'PY' 2>/dev/null || echo gpu0
import time
import dbus
stats = dbus.Interface(dbus.SessionBus().get_object("org.kde.ksystemstats1", "/org/kde/ksystemstats1"),
                       "org.kde.ksystemstats1")
temps = sorted(str(k) for k in stats.allSensors().keys()
               if str(k).startswith("gpu/gpu") and str(k).endswith("/temperature"))
stats.subscribe(temps)
time.sleep(1.5)                            # sensors only update once subscribed
values = {str(s[0]): float(s[1]) for s in stats.sensorData(temps)}
stats.unsubscribe(temps)
print(next((t.split("/")[1] for t in temps if values.get(t, 0) > 0), "gpu0"))
PY
)"
    echo "   GPU readout: $gpu"
    if [[ $gpu != gpu0 ]]; then
        qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
panels().forEach(function (p) {
  p.widgets("org.kde.plasma.systemmonitor").forEach(function (w) {
    w.currentConfigGroup = ["Sensors"];
    w.writeConfig("highPrioritySensorIds", w.readConfig("highPrioritySensorIds").split("gpu/gpu0/").join("gpu/'"$gpu"'/"));
    [["SensorLabels", "GPU", " "], ["SensorColors", "130,205,245", "130,205,245,0"]].forEach(function (g) {
      w.currentConfigGroup = [g[0]];
      w.writeConfig("gpu/'"$gpu"'/usage", g[1]);
      w.writeConfig("gpu/'"$gpu"'/temperature", g[2]);
    });
  });
});' >/dev/null
    fi
fi

echo "== 6. wallpaper (all screens)"
plasma-apply-wallpaperimage "$data/wallpapers/$WP"   # the still image stays configured underneath
if [[ -n $WP_PLUGIN ]]; then
    qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
desktops().forEach(function (d) { d.wallpaperPlugin = "'"$WP_PLUGIN"'"; });' >/dev/null
fi

echo "== 7. restart the shell so the panels sit on screen 0"
# Scripted panels are saved on screen 0 (the primary monitor) but first drawn on the monitor in
# use; the view follows the saved screen only after a restart. A restart also makes plasmashell
# reload the settings written by script above.
systemctl --user restart plasma-plasmashell.service

echo "done. Undo: $here/restore.sh $backup"
if [[ $BAR == local.archipelago.menubar ]] && ! systemctl --user is-active --quiet pier.service; then
    echo "Archipelago's dock is Pier: https://github.com/TryCoffee/pier"
fi
