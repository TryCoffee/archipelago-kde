#!/usr/bin/env python3
"""Generate minimalist wallpapers as Plasma wallpaper packages.

  ./wallpaper.py NAME [outdir]     NAME: Harbor | Archipelago
                                   default outdir: build/wallpapers/NAME

Original artwork: a dusk gradient, a soft glow and three calm layered waves with a thin
rim of light, plus fine grain so the gradients don't band. Archipelago adds the Arch
Linux logo (from /usr/share/pixmaps/archlinux-logo.svg) as a quiet emblem.
5120x2880 = 2x a 2560x1440 monitor (sharp on 1440p, fine on 4K).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

W, H = 5120, 2880
CHUNK = 288                     # rows per pass, keeps memory low


def c(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255


SPECS = {
    "Harbor": {
        "sky": (c("#0a0d15"), c("#1b2342")),
        "glow": (c("#3b4fa0"), (0.70, 0.26), (0.34, 0.26), 0.42),
        # (base y, [(amplitude, frequency, phase)...], top, bottom, rim, rim strength)
        "waves": [
            (0.58, [(0.040, 0.55, 0.15), (0.012, 1.7, 1.3)], c("#222d55"), c("#141a33"), c("#5b74c9"), 0.30),
            (0.70, [(0.035, 0.75, 2.10), (0.010, 2.1, 0.4)], c("#172042"), c("#0e1328"), c("#4a7fe8"), 0.40),
            (0.82, [(0.030, 0.62, 4.00), (0.009, 1.9, 2.6)], c("#0f1430"), c("#080a14"), c("#2f86ff"), 0.55),
        ],
        "logo": None,
    },
    "Archipelago": {
        "sky": (c("#05070b"), c("#0c1722")),
        "glow": (c("#1793d1"), (0.50, 0.34), (0.30, 0.24), 0.20),
        "waves": [
            (0.64, [(0.030, 0.50, 1.10), (0.010, 1.6, 0.2)], c("#0f2433"), c("#0a1620"), c("#2a7fb0"), 0.28),
            (0.74, [(0.028, 0.70, 3.00), (0.009, 2.2, 1.7)], c("#0b1b28"), c("#070f17"), c("#1793d1"), 0.42),
            (0.85, [(0.024, 0.58, 5.20), (0.008, 1.8, 0.9)], c("#08121b"), c("#04070b"), c("#4cb3ec"), 0.55),
        ],
        # Arch logo: centre (x, y) as fractions, height as a fraction of H, two-stop fill, glow
        "logo": {"svg": "/usr/share/pixmaps/archlinux-logo.svg", "centre": (0.5, 0.36), "height": 0.17,
                 "top": c("#3aa6e0"), "bottom": c("#0f6c9c"), "alpha": 0.92,
                 "glow": c("#1793d1"), "glow_alpha": 0.35, "glow_blur": 0.018},
    },
}


def logo_layers(spec):
    """Rasterise the logo's main shape: returns (x0, y0, mask, glow_mask) in output pixels."""
    lg = spec["logo"]
    h = int(H * lg["height"])
    import re
    svg = Path(lg["svg"]).read_text()
    path = re.findall(r'<path d="([^"]+)"', svg)[0]          # the A, without the TM marks
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "logo.svg"
        src.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="8 8 240 240">'
                       f'<path fill="#ffffff" fill-rule="evenodd" d="{path}"/></svg>')
        png = Path(td) / "logo.png"
        subprocess.run(["magick", "-background", "none", "-density", "1200", str(src),
                        "-resize", f"x{h}", str(png)], check=True)
        img = Image.open(png).convert("RGBA")
    mask = np.asarray(img.getchannel("A"), dtype=np.float32) / 255
    pad = int(H * lg["glow_blur"] * 4)
    big = Image.new("L", (img.width + 2 * pad, img.height + 2 * pad), 0)
    big.paste(img.getchannel("A"), (pad, pad))
    glow = np.asarray(big.filter(ImageFilter.GaussianBlur(H * lg["glow_blur"])), dtype=np.float32) / 255
    cx, cy = lg["centre"]
    x0 = int(W * cx - img.width / 2)
    y0 = int(H * cy - img.height / 2)
    return x0, y0, mask, x0 - pad, y0 - pad, glow


def blend_region(img, r0, layer, lx, ly, colour_fn, alpha):
    """Alpha-blend `layer` (h, w mask) placed at (lx, ly) into the chunk starting at row r0."""
    rows = img.shape[0]
    top, bottom = max(ly, r0), min(ly + layer.shape[0], r0 + rows)
    if top >= bottom:
        return
    sub = layer[top - ly:bottom - ly] * alpha
    left, right = max(lx, 0), min(lx + layer.shape[1], W)
    sub = sub[:, left - lx:right - lx]
    col = colour_fn(np.arange(top, bottom, dtype=np.float32)[:, None])
    region = img[top - r0:bottom - r0, left:right]
    region[:] = region * (1 - sub[..., None]) + col * sub[..., None]


def render(spec):
    sky_top, sky_bottom = spec["sky"]
    glow_c, glow_at, glow_size, glow_k = spec["glow"]
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    curves = []
    for base, harmonics, *_ in spec["waves"]:
        y = np.full((1, W), base, dtype=np.float32)
        for amp, freq, phase in harmonics:
            y += amp * np.sin(2 * np.pi * freq * x + phase)
        curves.append(y)
    logo = logo_layers(spec) if spec["logo"] else None

    rng = np.random.default_rng(1204)
    out = np.empty((H, W, 3), dtype=np.uint8)
    for r0 in range(0, H, CHUNK):
        y = (np.arange(r0, min(r0 + CHUNK, H), dtype=np.float32)[:, None] + 0.5) / H
        t = np.clip(y, 0, 1) ** 1.35
        img = sky_top + (sky_bottom - sky_top) * t[..., None]
        img = np.broadcast_to(img, (y.shape[0], W, 3)).copy()
        g = np.exp(-(((x - glow_at[0]) / glow_size[0]) ** 2 + ((y - glow_at[1]) / glow_size[1]) ** 2))
        img += g[..., None] * glow_c * glow_k

        if logo:                                   # emblem sits behind the waves
            lg = spec["logo"]
            lx, ly, mask, gx, gy, glow = logo
            blend_region(img, r0, glow, gx, gy, lambda rows: lg["glow"], lg["glow_alpha"])
            h0, h1 = ly, ly + mask.shape[0]
            blend_region(img, r0, mask, lx, ly,
                         lambda rows: lg["top"] + (lg["bottom"] - lg["top"]) *
                         np.clip((rows - h0) / (h1 - h0), 0, 1)[..., None], lg["alpha"])

        for (base, _, top, bottom, rim, rim_k), curve in zip(spec["waves"], curves):
            d = (y - curve) * H                                  # pixels below the wave edge
            mask = np.clip(d / 1.6 + 0.5, 0, 1)                  # anti-aliased edge
            depth = np.clip(d / (H * 0.30), 0, 1)
            col = top + (bottom - top) * depth[..., None]
            glow_l = np.exp(-np.maximum(d, 0) / (H * 0.0035)) * rim_k
            haze = np.exp(-np.maximum(d, 0) / (H * 0.05)) * rim_k * 0.18
            col += (glow_l + haze)[..., None] * rim
            img = img * (1 - mask[..., None]) + col * mask[..., None]

        img += rng.normal(0, 1.1 / 255, img.shape).astype(np.float32)   # grain / dither
        out[r0:r0 + y.shape[0]] = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    return out


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "Harbor"
    spec = SPECS[name]
    root = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "build/wallpapers" / name
    (root / "contents/images").mkdir(parents=True, exist_ok=True)
    img = Image.fromarray(render(spec))
    img.save(root / f"contents/images/{W}x{H}.jpg", quality=94, subsampling=0, optimize=True)
    img.resize((W // 2, H // 2), Image.LANCZOS).save(root / "contents/screenshot.jpg", quality=90)
    (root / "metadata.json").write_text(json.dumps({
        "KPlugin": {"Authors": [{"Name": "TryCoffee"}], "Id": name, "License": "CC0-1.0", "Name": name}
    }, indent=4) + "\n")
    print(f"wallpaper {root}")


if __name__ == "__main__":
    main()
