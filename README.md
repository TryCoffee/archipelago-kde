# archipelago-kde

Plasma 6 global themes generated from one palette file. The headline is **Archipelago**: a
macOS-shaped desktop (top bar, dock) with an Arch Linux identity, line-style window buttons, a live
CPU/RAM/GPU readout and an animated wallpaper. Six more themes come out of the same generator.

![Archipelago](screenshots/archipelago.png)

## Archipelago

- **Colours:** Arch blue `#1793d1` on cool near-black greys, dark text on the accent so selections
  stay readable.
- **Icons and style:** Papirus-Dark icons, MacTahoe-Dark Plasma style, the Darkly widget style.
- **Window decoration:** MacTahoe-Dark's decoration recoloured to the scheme, with thin line buttons
  (minimise, maximise, close) on the right. `buttons.py` also has two other styles: `orbs` and `peaks`.

  ![Button styles](screenshots/archipelago-buttons.png)
- **Top bar:** Arch logo menu, a text readout `CPU 7%  RAM 38%  GPU 23%  40 °C`, the system tray and a
  monospace clock. No global menu: menus stay in the apps.
- **Wallpaper:** an animated version of the still wallpaper (`local.archipelago.flow`, see below).
- **Dock:** [Pier](https://github.com/TryCoffee/pier), a separate project.

## The other themes

![All themes](screenshots/all-themes.jpg)

| Theme | |
|---|---|
| **Harbor** | macOS-style: graphite greys, a system-blue accent, traffic-light buttons, a top bar and a dock. |
| **Basalt** | Neutral graphite with an indigo-violet accent. Calm, low-contrast chrome, crisp text. |
| **Lunar** | Near-black and monochrome, a white beam for selection and the full spectrum for status colours. |
| **Fjord** | Cool blue-slate with a bright sea-green accent and dark text on selections. |
| **Tungsten** | Warm espresso darks with an amber filament accent, like a lamp in a dark garage. |
| **Linen** | Warm off-white paper with ink-dark text and a cobalt accent. The light one. |

Every theme passes the WCAG contrast checks in `build.py` (the build fails otherwise); the results
are in [contrast-report.md](contrast-report.md).

## Requirements

Tested on Arch/CachyOS with Plasma 6.8 on Wayland.

- **To build:** Python 3 with `python-numpy`, `python-pillow` and `pyside6` (previews),
  `imagemagick`, `qt6-shadertools` (the animated wallpaper's shaders).
- **For the themes as designed:** the [Darkly](https://github.com/Bali10050/Darkly) widget style
  (AUR `darkly-bin`); `papirus-icon-theme` (Archipelago);
  [MacTahoe KDE](https://github.com/vinceliuice/MacTahoe-kde) (Plasma style and decoration base for
  Harbor and Archipelago).
- **For `apply-mac.sh`:** the Inter font (`inter-font`), `ttf-jetbrains-mono` (Archipelago's clock),
  `python-dbus` (picks the GPU for the readout).

## Build and install

```sh
./build.py        # colour schemes, global themes, decorations, wallpapers, the animated wallpaper, previews
./install.sh      # copies build/ into ~/.local/share and ~/.config/ghostty/themes; applies nothing
```

Then pick a theme in *System Settings > Colours & Themes > Global Theme*, or:

```sh
plasma-apply-lookandfeel -a local.fjord.desktop
```

A global theme sets colours, widget style, icons, Plasma style and window decoration. It leaves your
cursor, splash screen, wallpaper and panels alone.

### The full macOS-style setup

Harbor and Archipelago are more than a global theme. `apply-mac.sh` sets everything:

```sh
./apply-mac.sh archipelago      # or: harbor
```

It applies the global theme, the window buttons (Harbor left, Archipelago right) and Inter as the
UI font, **replaces all your panels** with the theme's top bar (Harbor also gets a dock panel), sets the
wallpaper and restarts plasmashell. Before changing anything it saves the files it touches with
`backup.sh` to `~/.local/state/archipelago-kde/backups/<date-time>/` and prints the undo command:

```sh
./restore.sh ~/.local/state/archipelago-kde/backups/<date-time>
```

`restore.sh` puts the colours, icons, Plasma style, cursor, fonts and window buttons back with KDE's
own tools, then the panels and wallpaper (plasmashell is stopped for that). Add `--dry-run` to see
what it would do.

Archipelago has no dock panel; install [Pier](https://github.com/TryCoffee/pier) for that.

## The animated wallpaper

![Archipelago Flow with the Pier dock](screenshots/archipelago-flow.jpg)

`local.archipelago.flow` is a Plasma wallpaper plugin made from the same description as the still
image: the waves flow, soft "ink" drifts through the sky and the glow breathes. It is drawn on the GPU
(GLSL shaders), the soft part at half resolution, 20 updates a second.

- **Switch it off and on** from the desktop's right-click menu (*Stop Wallpaper Animation* /
  *Animate Wallpaper*) or on the wallpaper's page in *Configure Desktop and Wallpaper*. One switch
  for all screens. Off, the scene stands still and costs nothing.
- **Pauses by itself** on a screen covered by a maximized or fullscreen window (games, video).
- Cost while animating, measured on an RTX 3060 Ti at 1440p: about 4 % of one CPU core per screen.

Preview without Plasma: `qml build/flow-preview/local.archipelago.flow.qml -- --speed=8`.

## Files

- `themes.py`: the palettes, the only file to edit for colours.
- `build.py`: writes `.colors` schemes, the `local.<name>.desktop` global themes and Ghostty themes,
  recolours the decorations, runs the contrast checks and the previews.
- `buttons.py`: window button artwork for the recoloured decoration; `./buttons.py --sheet OUT.png`
  renders the style comparison above.
- `wallpaper.py`: the still wallpapers. `flow.py` + `flow/`: the animated wallpaper plugin.
- `preview.py`: offscreen previews with the real Darkly style and the scheme loaded as KDE apps load it.
- `layouts/`: the top bars and Harbor's dock (Plasma layout templates).
- `install.sh`, `apply-mac.sh`, `backup.sh`, `restore.sh`.

## Notes for theme builders

- Darkly paints menu hover with DecorationFocus and the Selection text on top, so "selection text on
  focus colour" needs its own contrast check.
- `plasma-apply-lookandfeel` (6.8) writes the package's choices into `~/.config/kdedefaults/` and removes
  personal overrides that equal them; it writes the colours into `kdeglobals`.
- GTK apps follow KDE only through the gtkconfig module, which resyncs on KConfig change notifications:
  write keys with `kwriteconfig6 --notify`.
- plasmashell keeps a loaded QML file in memory: after reinstalling a wallpaper plugin, restart
  plasmashell to load it. Its journal keeps warnings only, so a plugin's `console.info` never shows up.
- Previews run with no session D-Bus and a throwaway `XDG_CONFIG_HOME`, so nothing reaches your desktop.

## Licence

MIT, see [LICENSE](LICENSE). The generated wallpapers are CC0.

The Arch Linux logo (Archipelago's menu icon and wallpaper emblem) is a trademark of the Arch Linux
project and is not covered by the MIT licence; see the
[Arch Linux trademark policy](https://terms.archlinux.org/docs/trademark-policy/). MacTahoe
(GPL-3.0, by vinceliuice) is read at build time as the base of the recoloured decoration and is not
included in this repository.
