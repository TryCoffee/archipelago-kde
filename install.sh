#!/usr/bin/env bash
# Copy the built themes into place. Adds files only: nothing is applied, and no
# existing setting is changed. Pick a theme afterwards in System Settings > Colours &
# Themes > Global Theme (or: plasma-apply-lookandfeel -a local.<name>.desktop).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
b="$here/build"
[[ -d $b/color-schemes ]] || { echo "run ./build.py first" >&2; exit 1; }
# a --no-preview build has no thumbnails: never install that over packages that have them
for pkg in "$b"/look-and-feel/*/; do
    [[ -f $pkg/contents/previews/preview.png ]] \
        || { echo "$(basename "$pkg") has no preview: run ./build.py without --no-preview" >&2; exit 1; }
done

data="${XDG_DATA_HOME:-$HOME/.local/share}"
conf="${XDG_CONFIG_HOME:-$HOME/.config}"

install -d "$data/color-schemes" "$data/plasma/look-and-feel" "$conf/ghostty/themes"
install -m 644 "$b"/color-schemes/*.colors "$data/color-schemes/"
for pkg in "$b"/look-and-feel/*/; do
    id="$(basename "$pkg")"
    [[ $id == local.*.desktop ]] || { echo "refusing to replace $id" >&2; exit 1; }
    rm -rf -- "$data/plasma/look-and-feel/$id"
    cp -r -- "$pkg" "$data/plasma/look-and-feel/$id"
done
install -m 644 "$b"/ghostty/* "$conf/ghostty/themes/"

# icons used by the layouts (our own names only)
for f in "$here"/assets/*-symbolic.svg; do
    install -Dm644 "$f" "$data/icons/hicolor/scalable/apps/$(basename "$f")"
done

# wallpapers (still + animated plugins), panel layout templates, recoloured window decorations:
# only names this project owns are ever replaced
OWN=(Harbor Archipelago local.harbor.* local.archipelago.*)
for kind in wallpapers wallpaper-plugins layout-templates aurorae; do
    [[ -d $b/$kind ]] || continue
    case $kind in
        wallpapers)       dest="$data/wallpapers" ;;
        wallpaper-plugins) dest="$data/plasma/wallpapers" ;;
        layout-templates) dest="$data/plasma/layout-templates" ;;
        aurorae)          dest="$data/aurorae/themes" ;;
    esac
    install -d "$dest"
    for pkg in "$b/$kind"/*/; do
        id="$(basename "$pkg")"
        ok=0; for pat in "${OWN[@]}"; do [[ $id == $pat ]] && ok=1; done
        (( ok )) || { echo "refusing to replace $id" >&2; exit 1; }
        rm -rf -- "${dest:?}/$id"
        cp -r -- "$pkg" "$dest/$id"
    done
done

echo "Installed:"
ls -1 "$b"/color-schemes "$b"/look-and-feel "$b"/ghostty | sed 's/^/  /'
