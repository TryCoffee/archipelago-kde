#!/usr/bin/env python3
"""Build KDE colour schemes, Plasma global themes and Ghostty themes from themes.py.

  ./build.py              build everything into build/ (incl. previews)
  ./build.py --no-preview skip the Qt preview renders

Nothing here touches the live desktop; install.sh copies build/ into place,
and applying a theme is a separate, deliberate step.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from themes import THEMES

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"

# Shared by every global theme unless a theme overrides it.
WIDGET_STYLE = "Darkly"             # Qt widget style (package: darkly)
DECORATION_LIB = "org.kde.darkly"
DECORATION_THEME = "Bryza"          # Darkly's own window decoration
PLASMA_THEME = "default"            # Breeze Plasma style, follows the colour scheme
# Cursor and splash screen: None = a theme leaves the user's own alone. Set a theme name to
# make every global theme switch to it.
CURSOR = None
SPLASH = None


# ---------------------------------------------------------------- colour maths
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_str(h):
    return ",".join(str(c) for c in hex2rgb(h))


def mix(a, b, t):
    """t=0 -> a, t=1 -> b."""
    ra, rb = hex2rgb(a), hex2rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ra, rb))


def luminance(h):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in hex2rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------------------------------------------------------------- .colors
def colour_groups(t):
    """Return an ordered list of (group, [(key, value-hex-or-raw)])."""
    def fg_set(fg, dim, active, link, visited, neg, neu, pos, focus):
        return [
            ("DecorationFocus", focus), ("DecorationHover", focus),
            ("ForegroundActive", active), ("ForegroundInactive", dim),
            ("ForegroundLink", link), ("ForegroundNegative", neg),
            ("ForegroundNeutral", neu), ("ForegroundNormal", fg),
            ("ForegroundPositive", pos), ("ForegroundVisited", visited),
        ]

    main = fg_set(t["fg"], t["fg_dim"], t["accent_text"], t["link"], t["visited"],
                  t["negative"], t["neutral"], t["positive"], t["focus"])

    def bg(normal, alt):
        return [("BackgroundAlternate", alt), ("BackgroundNormal", normal)]

    sel_dim = mix(t["on_accent"], t["accent"], 0.30)
    selection = fg_set(t["on_accent"], sel_dim, t["on_accent"], t["sel_link"], t["sel_visited"],
                       t["sel_negative"], t["sel_neutral"], t["sel_positive"], t["focus"])

    if t["dark"]:
        comp = main
    else:
        comp = fg_set(t["comp_fg"], t["comp_fg_dim"], t["comp_accent_text"], t["comp_link"],
                      t["comp_visited"], t["comp_negative"], t["comp_neutral"],
                      t["comp_positive"], t["focus"])

    def srt(pairs):
        return sorted(pairs, key=lambda kv: kv[0])

    return [
        ("ColorEffects:Disabled", [("Color", "56,56,56"), ("ColorAmount", "0"), ("ColorEffect", "0"),
                                   ("ContrastAmount", "0.65"), ("ContrastEffect", "1"),
                                   ("IntensityAmount", "0.1"), ("IntensityEffect", "2")]),
        ("ColorEffects:Inactive", [("ChangeSelectionColor", "true"), ("Color", "112,111,110"),
                                   ("ColorAmount", "0.025"), ("ColorEffect", "2"),
                                   ("ContrastAmount", "0.1"), ("ContrastEffect", "2"),
                                   ("Enable", "false"), ("IntensityAmount", "0"),
                                   ("IntensityEffect", "0")]),
        ("Colors:Button", srt(bg(t["button"], t["accent_alt"]) + main)),
        ("Colors:Complementary", srt(bg(t["comp_bg"], t["comp_alt"]) + comp)),
        ("Colors:Header", srt(bg(t["header"], t["window"]) + main)),
        ("Colors:Header][Inactive", srt(bg(t["header_in"], t["header"]) + main)),
        ("Colors:Selection", srt(bg(t["accent"], t["accent_alt"]) + selection)),
        ("Colors:Tooltip", srt(bg(t["tooltip"], t["window"]) + main)),
        ("Colors:View", srt(bg(t["view"], t["view_alt"]) + main)),
        ("Colors:Window", srt(bg(t["window"], t["window_alt"]) + main)),
        ("General", [("ColorScheme", t["id"]), ("Name", t["name"]), ("shadeSortColumn", "true")]),
        ("KDE", [("contrast", "4")]),
        ("WM", [("activeBackground", t["header"]), ("activeBlend", t["fg"]),
                ("activeForeground", t["fg"]), ("inactiveBackground", t["header_in"]),
                ("inactiveBlend", t["fg_dim"]), ("inactiveForeground", t["fg_dim"])]),
    ]


def render_groups(groups, extra=None):
    """KConfig text. Values starting with '#' are converted to r,g,b."""
    extra = extra or {}
    out = []
    seen = set()
    for name, pairs in groups:
        pairs = list(pairs) + extra.get(name, [])
        seen.add(name)
        out.append(f"[{name}]")
        out += [f"{k}={rgb_str(v) if str(v).startswith('#') else v}" for k, v in pairs]
        out.append("")
    for name, pairs in extra.items():
        if name not in seen:
            out.append(f"[{name}]")
            out += [f"{k}={v}" for k, v in pairs]
            out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- checks
def check(t):
    """WCAG 2 contrast checks. Returns a list of (label, ratio, minimum)."""
    rows = []

    def need(label, a, b, minimum):
        rows.append((label, contrast(a, b), minimum))

    for surf in ("window", "view", "button", "header", "tooltip"):
        need(f"text on {surf}", t["fg"], t[surf], 7.0)
    for surf in ("window", "view"):
        need(f"dim text on {surf}", t["fg_dim"], t[surf], 4.5)
        need(f"accent text on {surf}", t["accent_text"], t[surf], 4.5)
        for k in ("link", "visited", "negative", "neutral", "positive"):
            need(f"{k} on {surf}", t[k], t[surf], 4.5)
    need("text on selection", t["on_accent"], t["accent"], 4.5)
    # Darkly paints menu hover with DecorationFocus and Selection text on top
    need("text on menu hover", t["on_accent"], t["focus"], 4.5)
    need("dim text on selection", mix(t["on_accent"], t["accent"], 0.30), t["accent"], 3.0)
    for k in ("sel_link", "sel_visited", "sel_negative", "sel_neutral", "sel_positive"):
        need(f"{k} on selection", t[k], t["accent"], 3.0)
    need("focus ring vs window", t["focus"], t["window"], 3.0)
    need("accent fill vs window", t["accent"], t["window"], 3.0)
    cfg = t if not t["dark"] else {"comp_fg": t["fg"], "comp_fg_dim": t["fg_dim"]}
    need("complementary text", cfg["comp_fg"], t["comp_bg"], 7.0)
    need("complementary dim text", cfg["comp_fg_dim"], t["comp_bg"], 4.5)

    term = t["term"]
    need("term fg", term["foreground"], term["background"], 7.0)
    need("term selection text", term["sel_fg"], term["sel_bg"], 4.5)
    need("term cursor", term["cursor"], term["background"], 3.0)
    names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    for i, c in enumerate(term["ansi"]):
        n = ("bright " if i >= 8 else "") + names[i % 8]
        if i % 8 == 0 and i < 8:
            continue                      # ANSI black: background-ish by design
        if i % 8 == 7 and not t["dark"]:
            continue                      # ANSI white on a light terminal: background-ish
        if i == 8:
            need(f"term {n}", c, term["background"], 3.0)   # comments / dim text
        else:
            need(f"term {n}", c, term["background"], 4.5)
    return rows


# ---------------------------------------------------------------- outputs
def lnf_id(t):
    return f"local.{t['id'].lower()}.desktop"


def write_theme(t, preview):
    scheme_dir = BUILD / "color-schemes"
    lnf_dir = BUILD / "look-and-feel" / lnf_id(t)
    ghost_dir = BUILD / "ghostty"
    for d in (scheme_dir, lnf_dir / "contents" / "previews", ghost_dir):
        d.mkdir(parents=True, exist_ok=True)

    groups = colour_groups(t)
    header = (f"# {t['name']} colour scheme. Generated by archipelago-kde's build.py; "
              "edit themes.py, not this file.\n\n")
    scheme = scheme_dir / f"{t['id']}.colors"
    scheme.write_text(header + render_groups(groups))

    meta = {
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": "TryCoffee"}],
            "Category": "",
            "Description": t["blurb"],
            "Id": lnf_id(t),
            "License": "MIT",
            "Name": t["name"],
            "Version": "1.0",
        },
        "X-Plasma-APIVersion": "2",
    }
    (lnf_dir / "metadata.json").write_text(json.dumps(meta, indent=4) + "\n")
    deco = t.get("decoration", {"library": DECORATION_LIB, "theme": DECORATION_THEME})
    (lnf_dir / "contents" / "defaults").write_text(
        f"[kdeglobals][KDE]\nwidgetStyle={t.get('widget_style', WIDGET_STYLE)}\n\n"
        f"[kdeglobals][General]\nColorScheme={t['id']}\n\n"
        f"[kdeglobals][Icons]\nTheme={t['icons']}\n\n"
        f"[plasmarc][Theme]\nname={t.get('plasma_theme', PLASMA_THEME)}\n\n"
        + (f"[kcminputrc][Mouse]\ncursorTheme={CURSOR}\n\n" if CURSOR else "")
        + "[kwinrc][org.kde.kdecoration2]\n" + "".join(f"{k}={v}\n" for k, v in deco.items())
        + (f"\n[ksplashrc][KSplash]\nEngine=KSplashQML\nTheme={SPLASH}\n" if SPLASH else "")
    )

    term = t["term"]
    lines = [f"palette = {i}={c}" for i, c in enumerate(term["ansi"])]
    lines += [f"background = {term['background']}", f"foreground = {term['foreground']}",
              f"cursor-color = {term['cursor']}", f"cursor-text = {term['background']}",
              f"selection-background = {term['sel_bg']}",
              f"selection-foreground = {term['sel_fg']}"]
    (ghost_dir / t["name"]).write_text("\n".join(lines) + "\n")

    if preview:
        cfg = BUILD / "preview-config" / t["id"]
        cfg.mkdir(parents=True, exist_ok=True)
        extra = {"KDE": [("widgetStyle", WIDGET_STYLE)], "Icons": [("Theme", t["icons"])]}
        (cfg / "kdeglobals").write_text(render_groups(groups, extra))
        full = BUILD / "previews" / f"{t['id']}.png"
        full.parent.mkdir(parents=True, exist_ok=True)
        env = {k: v for k, v in os.environ.items()
               if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY",
                            "QT_STYLE_OVERRIDE", "QT_QPA_PLATFORMTHEME", "XDG_CONFIG_DIRS")}
        cache = BUILD / "preview-cache" / t["id"]
        cache.mkdir(parents=True, exist_ok=True)
        # No route to the session bus: libdbus falls back to $XDG_RUNTIME_DIR/bus, and a live
        # global menu there makes Qt's offscreen QMenuBar crash (seen 2026-12-04).
        runtime = BUILD / "preview-runtime"
        runtime.mkdir(mode=0o700, exist_ok=True)
        env.update(QT_QPA_PLATFORM="offscreen", QT_QPA_PLATFORMTHEME="kde",
                   XDG_CONFIG_HOME=str(cfg), XDG_CONFIG_DIRS="/etc/xdg",
                   XDG_CACHE_HOME=str(cache), XDG_RUNTIME_DIR=str(runtime),
                   DBUS_SESSION_BUS_ADDRESS=f"unix:path={runtime}/no-bus")
        subprocess.run([sys.executable, "-I", str(ROOT / "preview.py"), json.dumps(t), str(full)],
                       env=env, check=True, cwd=str(ROOT))
        prev = lnf_dir / "contents" / "previews"
        shutil.copy(full, prev / "preview.png")
        subprocess.run(["magick", str(full), "-quality", "90", str(prev / "fullscreenpreview.jpg")],
                       check=True)


def build_aurorae(t):
    """Copy an installed aurorae theme under the theme's name, title bar recoloured to its Header."""
    src = next(p for p in (Path.home() / ".local/share/aurorae/themes" / t["aurorae_from"],
                           Path("/usr/share/aurorae/themes") / t["aurorae_from"]) if p.is_dir())
    dst = BUILD / "aurorae" / t["id"]
    shutil.copytree(src, dst)
    (dst / f"{t['aurorae_from']}rc").rename(dst / f"{t['id']}rc")
    # MacTahoe-Dark: #333333 active title bar, #242424 inactive, #363636 its top highlight
    swaps = {"#333333": t["header"], "#242424": t["header_in"], "#363636": mix(t["header"], "#ffffff", 0.04)}
    svg = (dst / "decoration.svg").read_text()
    for old, new in swaps.items():
        assert old in svg, f"{old} not in {src}/decoration.svg: recheck the colours"
        svg = svg.replace(old, new).replace(old.upper(), new)
    (dst / "decoration.svg").write_text(svg)
    meta = json.loads((dst / "metadata.json").read_text())
    meta["KPlugin"].update(Id=t["id"], Name=t["id"],
                           Description=f"{t['aurorae_from']} decoration recoloured for {t['name']} (GPL-3.0)")
    (dst / "metadata.json").write_text(json.dumps(meta, indent=4) + "\n")
    desk = (dst / "metadata.desktop").read_text().replace(t["aurorae_from"], t["id"])
    (dst / "metadata.desktop").write_text(desk)
    if "buttons" in t:  # replace the traffic lights with our own button style
        from buttons import palette_from_theme, write_buttons
        write_buttons(dst, t["buttons"], palette_from_theme(t))


def main():
    preview = "--no-preview" not in sys.argv
    failed = False
    report = ["# Contrast report (WCAG 2 ratios)", ""]
    for t in THEMES:
        rows = check(t)
        bad = [r for r in rows if r[1] < r[2]]
        failed |= bool(bad)
        report.append(f"## {t['name']}: {len(rows) - len(bad)}/{len(rows)} pass")
        report += [f"- {'FAIL' if r < m else 'ok  '} {label}: {r:.2f} (min {m})"
                   for label, r, m in rows if r < m or "text on" in label or label.startswith("term fg")]
        report.append("")
    (ROOT / "contrast-report.md").write_text("\n".join(report))
    print("\n".join(report))
    if failed:
        sys.exit("contrast check failed: fix themes.py")
    if BUILD.exists():
        shutil.rmtree(BUILD)
    # wallpapers first: the previews draw on them
    for name in sorted({t["wallpaper"] for t in THEMES if "wallpaper" in t}):
        subprocess.run([sys.executable, "-I", str(ROOT / "wallpaper.py"), name, str(BUILD / "wallpapers" / name)],
                       check=True)
    # animated versions of those wallpapers: Plasma wallpaper plugins local.<name>.flow (flow.py)
    for name in sorted({t["wallpaper"] for t in THEMES if t.get("flow")}):
        subprocess.run([sys.executable, "-I", str(ROOT / "flow.py"), name,
                        str(BUILD / "wallpaper-plugins" / f"local.{name.lower()}.flow")], check=True)
    # recoloured window decorations (aurorae SVG themes): title bar = the theme's Header colours
    for t in THEMES:
        if "aurorae_from" in t:
            build_aurorae(t)
    for t in THEMES:
        if "wallpaper" in t:
            img = sorted((BUILD / "wallpapers" / t["wallpaper"] / "contents" / "images").iterdir())[-1]
            t["wallpaper_image"] = str(img)
    # panel layout templates (show up under Add Panel; apply-mac.sh loads them)
    if (ROOT / "layouts").is_dir():
        shutil.copytree(ROOT / "layouts", BUILD / "layout-templates")
    for t in THEMES:
        write_theme(t, preview)
        print(f"built {t['name']}")
    if preview:
        sheet = BUILD / "previews" / "all-themes.png"
        subprocess.run(["magick", "montage", *[str(BUILD / "previews" / f"{t['id']}.png") for t in THEMES],
                        "-tile", "2x", "-geometry", "800x500+8+8", "-background", "#2b2b2b",
                        str(sheet)], check=True)
        print(f"contact sheet {sheet}")


if __name__ == "__main__":
    main()
