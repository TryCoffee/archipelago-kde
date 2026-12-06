#!/usr/bin/env python3
"""Window-button SVGs for an aurorae decoration, in "Arch" styles.

  write_buttons(dest_dir, style, palette)    style: orbs | lines | peaks

Aurorae renders each button state by element id (active-center, hover-center, pressed-center,
inactive-center, hover-inactive-center, deactivated-center, deactivated-inactive-center), scaled
into the button box (16 px here); every state group therefore carries an invisible 16x16 rect
that fixes its bounds. Only plain SVG (KWin draws these with QtSvg): no filters, no CSS.
"""
import re
from pathlib import Path

STATES = ["active", "hover", "pressed", "inactive", "hover-inactive", "deactivated", "deactivated-inactive"]
ARCH_LOGO = "/usr/share/pixmaps/archlinux-logo.svg"   # the "A", from the filesystem package


def _arch_path():
    svg = Path(ARCH_LOGO).read_text()
    return re.findall(r'<path d="([^"]+)"', svg)[0]   # main shape, without the TM marks


def _glyph(kind, colour, width=1.5):
    """Line symbols drawn in a 16x16 box."""
    s = f'stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "close":
        return f'<path d="M5 5 L11 11 M11 5 L5 11" {s}/>'
    if kind == "minimize":
        return f'<path d="M4.5 8.5 H11.5" {s}/>'
    if kind == "maximize":
        return f'<rect x="4.75" y="4.75" width="6.5" height="6.5" rx="1.2" {s}/>'
    if kind == "restore":  # two overlapping windows
        return (f'<rect x="4" y="6.25" width="5.75" height="5.75" rx="1" {s}/>'
                f'<path d="M6.25 4 H12 V9.75" {s}/>')
    return ""


def _state_group(state, x, body):
    return (f'<g id="{state}-center" transform="translate({x},0)">'
            f'<rect width="16" height="16" fill="#000000" opacity="0"/>{body}</g>')


def _style_orbs(kind, state, p):
    """Round buttons like before, but Arch-blue for close and slate for the rest; symbol on hover."""
    accent = kind == "close"
    fill = {
        "active": p["blue"] if accent else p["slate"],
        "hover": p["blue_light"],
        "pressed": p["blue_dark"],
        "inactive": p["grey"],
        "hover-inactive": p["blue_light"],
        "deactivated": p["grey_dark"],
        "deactivated-inactive": p["grey_dark"],
    }[state]
    body = f'<circle cx="8" cy="8" r="6" fill="{fill}"/>'
    if state in ("hover", "pressed", "hover-inactive"):
        body += _glyph(kind, p["on_blue"], 1.4)
    return body


def _style_lines(kind, state, p):
    """Thin symbols, no shapes at rest; an Arch-blue tile on hover (filled blue for close)."""
    glyph_colour = {
        "active": p["fg"], "hover": p["blue_light"], "pressed": p["fg"],
        "inactive": p["fg_dim"], "hover-inactive": p["blue_light"],
        "deactivated": p["grey"], "deactivated-inactive": p["grey"],
    }[state]
    body = ""
    if state in ("hover", "hover-inactive"):
        if kind == "close":
            body += f'<rect x="1" y="1" width="14" height="14" rx="4" fill="{p["blue"]}"/>'
            glyph_colour = p["on_blue"]
        else:
            body += f'<rect x="1" y="1" width="14" height="14" rx="4" fill="{p["blue"]}" fill-opacity="0.22"/>'
    elif state == "pressed":
        body += f'<rect x="1" y="1" width="14" height="14" rx="4" fill="{p["blue_dark"]}"/>'
    return body + _glyph(kind, glyph_colour, 1.5)


def _style_peaks(kind, state, p):
    """Each button is a small Arch logo: close in Arch blue, the others slate; lighter on hover."""
    accent = kind == "close"
    fill = {
        "active": p["blue"] if accent else p["slate_light"],
        "hover": p["blue_light"],
        "pressed": p["blue_dark"],
        "inactive": p["grey"],
        "hover-inactive": p["blue_light"],
        "deactivated": p["grey_dark"],
        "deactivated-inactive": p["grey_dark"],
    }[state]
    # the logo's viewBox is 0..256; scale its main shape into a 13 px box centred in 16
    scale = 13.0 / 240.0
    return (f'<g transform="translate(1.5,1.2) scale({scale:.5f}) translate(-8,-8)">'
            f'<path d="{_arch_path()}" fill="{fill}" fill-rule="evenodd"/></g>')


STYLES = {"orbs": _style_orbs, "lines": _style_lines, "peaks": _style_peaks}


def button_svg(kind, style, palette):
    draw = STYLES[style]
    groups = "".join(_state_group(st, i * 20, draw(kind, st, palette)) for i, st in enumerate(STATES))
    width = len(STATES) * 20
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="16" viewBox="0 0 {width} 16">'
            f'{groups}</svg>\n')


def write_buttons(dest, style, palette):
    dest = Path(dest)
    for kind in ("close", "minimize", "maximize", "restore"):
        (dest / f"{kind}.svg").write_text(button_svg(kind, style, palette))


def palette_from_theme(t):
    """Button colours from a themes.py entry (Arch blue family + the theme's greys)."""
    return {
        "blue": t["accent"], "blue_light": t["accent_text"], "blue_dark": t.get("accent_dark", "#0f6c9c"),
        "on_blue": t["on_accent"], "fg": t["fg"], "fg_dim": t["fg_dim"],
        "slate": t.get("button_slate", "#3b4452"), "slate_light": t.get("button_slate_light", "#56627a"),
        "grey": t.get("button_grey", "#3a3f47"), "grey_dark": t.get("button_grey_dark", "#2a2e35"),
    }
