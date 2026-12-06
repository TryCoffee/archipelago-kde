#!/usr/bin/env bash
# Back up the Plasma settings apply-mac.sh changes, so restore.sh can put them back.
#   backup.sh    -> ${XDG_STATE_HOME:-~/.local/state}/archipelago-kde/backups/<date-time>/
# The backup's path is printed on the last line.
set -euo pipefail
C="${XDG_CONFIG_HOME:-$HOME/.config}"
dest="${XDG_STATE_HOME:-$HOME/.local/state}/archipelago-kde/backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$dest/config"
# theme keys, fonts, window buttons, cursor, splash, Plasma style, Darkly's own settings,
# panels + wallpaper (plasmashell's two files), the global theme's defaults layer, GTK output
FILES=(kdeglobals kwinrc kcminputrc ksplashrc plasmarc darklyrc
       plasma-org.kde.plasma.desktop-appletsrc plasmashellrc)
DIRS=(kdedefaults gtk-3.0 gtk-4.0 xsettingsd)
for f in "${FILES[@]}"; do [[ -e $C/$f ]] && cp -p "$C/$f" "$dest/config/"; done
for d in "${DIRS[@]}"; do [[ -d $C/$d ]] && cp -a "$C/$d" "$dest/config/"; done
echo "$dest"
