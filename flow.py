#!/usr/bin/env python3
"""Build an animated Plasma wallpaper plugin from a wallpaper.py scene.

  ./flow.py NAME [outdir]     NAME: Archipelago
                              default outdir: build/wallpaper-plugins/local.<name>.flow

Same scene as the still wallpaper (colours, glow, waves and emblem all come from
wallpaper.py SPECS, so the two cannot drift apart), set in motion on the GPU:
the waves flow, slow domain-warped "ink" drifts through the sky, the glow breathes.
At time 0 the waves match the still image exactly. Templates: flow/*.in.
Also writes build/flow-preview/ (a standalone window for testing the scene).
"""
import importlib.util
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("wallpaper", ROOT / "wallpaper.py")   # works under python -I
wp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wp)

QSB = "/usr/lib/qt6/bin/qsb"

# Motion. Everything slow, so it reads as calm water and not as a screensaver.
FLOW = {
    "Archipelago": {
        "speeds": [(0.09, -0.23), (-0.12, 0.29), (0.16, -0.35)],   # rad/s per harmonic, waves back to front
        "swell": 0.004,          # each wave also rises and falls this much (fraction of the height)
        "ink": ("#1793d1", "#4cb3ec"),
        "ink_k": 0.20,           # ink brightness on the sky (0.13 read as too faint in the previews)
        "ink_speed": 0.025,
        "breathe": 0.10,         # glow +-10 %
        "accent": "#1793d1",
    },
}


def vec(v):
    return "vec%d(%s)" % (len(v), ", ".join("%.5f" % float(x) for x in v))


def waves_glsl(spec, flow):
    out = []
    for i, ((base, harmonics, top, bottom, rim, rim_k), speeds) in enumerate(zip(spec["waves"], flow["speeds"])):
        terms = " + ".join(f"{amp:.5f} * sin({2 * math.pi * freq:.5f} * uv.x + {phase:.5f} + {w:.5f} * time)"
                           for (amp, freq, phase), w in zip(harmonics, speeds))
        out.append(f"""    // wave {i + 1} (wallpaper.py: base {base}, rim {rim_k})
    d = uv.y - ({base:.5f} + {flow['swell']:.5f} * sin(time * {0.05 + 0.02 * i:.3f}) + {terms});
    mask = clamp(d * pixelHeight + 0.5, 0.0, 1.0);
    depth = clamp(d / 0.30, 0.0, 1.0);
    c = mix({vec(top)}, {vec(bottom)}, depth);
    rim = (exp(-max(d, 0.0) / 0.0035) + exp(-max(d, 0.0) / 0.05) * 0.18) * {rim_k:.4f};
    c += rim * {vec(rim)};
    col = col * (1.0 - mask) + c * mask;
    alpha = alpha * (1.0 - mask) + mask;""")
    return "\n".join(out)


def fill(template, values):
    text = (ROOT / "flow" / template).read_text()
    for k, v in values.items():
        text = text.replace(f"@{k}@", str(v))
    leftover = re.findall(r"@[A-Z_]+@", text)
    if leftover:
        raise SystemExit(f"{template}: unfilled {leftover}")
    return text


def logo_png(spec, dest):
    """The emblem and its glow, composited over transparent exactly as wallpaper.py blends them."""
    lg = spec["logo"]
    x0, y0, mask, gx, gy, glow = wp.logo_layers(spec)
    gh, gw = glow.shape
    under = np.zeros((gh, gw, 4), np.float32)
    under[..., :3] = lg["glow"]
    under[..., 3] = glow * lg["glow_alpha"]
    over = np.zeros((gh, gw, 4), np.float32)
    mh, mw = mask.shape
    oy, ox = y0 - gy, x0 - gx
    t = np.clip(np.arange(mh, dtype=np.float32) / max(mh - 1, 1), 0, 1)[:, None, None]
    over[oy:oy + mh, ox:ox + mw, :3] = lg["top"] + (lg["bottom"] - lg["top"]) * t
    over[oy:oy + mh, ox:ox + mw, 3] = mask * lg["alpha"]
    to8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    Image.alpha_composite(to8(under), to8(over)).save(dest, optimize=True)
    return {"LOGO_CX": f"{(gx + gw / 2) / wp.W:.6f}", "LOGO_Y": f"{gy / wp.H:.6f}",
            "LOGO_H": f"{gh / wp.H:.6f}", "LOGO_ASPECT": f"{gw / gh:.6f}"}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "Archipelago"
    spec, flow = wp.SPECS[name], FLOW[name]
    pid = f"local.{name.lower()}.flow"
    root = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "build" / "wallpaper-plugins" / pid
    for sub in ("ui", "config", "shaders", "images"):
        (root / "contents" / sub).mkdir(parents=True, exist_ok=True)

    sky_top, sky_bottom = spec["sky"]
    glow_c, glow_at, glow_size, glow_k = spec["glow"]
    shaders = {
        "sky.frag": fill("sky.frag.in", {
            "SKY_TOP": vec(sky_top), "SKY_BOTTOM": vec(sky_bottom), "GLOW_C": vec(glow_c),
            "GLOW_AT": vec(glow_at), "GLOW_SIZE": vec(glow_size), "GLOW_K": f"{glow_k:.4f}",
            "INK_A": vec(wp.c(flow["ink"][0])), "INK_B": vec(wp.c(flow["ink"][1])),
            "INK_K": f"{flow['ink_k']:.4f}", "INK_SPEED": f"{flow['ink_speed']:.4f}",
            "BREATHE": f"{flow['breathe']:.4f}"}),
        "waves.frag": fill("waves.frag.in", {"WAVES": waves_glsl(spec, flow)}),
    }
    src = ROOT / "build" / "flow-src" / pid
    src.mkdir(parents=True, exist_ok=True)
    for fname, text in shaders.items():
        (src / fname).write_text(text)
        # SPIR-V (Vulkan) is always in; GLSL variants for the OpenGL RHI Plasma uses by default
        subprocess.run([QSB, "--glsl", "100 es,120,150", "-o", str(root / "contents/shaders" / f"{fname}.qsb"),
                        str(src / fname)], check=True)

    logo = logo_png(spec, root / "contents/images/logo.png") if spec["logo"] else None
    if logo is None:
        raise SystemExit(f"{name}: the flow scene expects an emblem")
    (root / "contents/ui/FlowScene.qml").write_text(fill("FlowScene.qml.in", {"NAME": name, **logo}))
    (root / "contents/ui/main.qml").write_text(fill("main.qml.in", {"NAME": name, "ACCENT": flow["accent"]}))
    (root / "contents/ui/CoverWatch.qml").write_text(fill("CoverWatch.qml.in", {"NAME": name}))
    # the animation switch: shared state (singleton), settings page, its config entry
    (root / "contents/ui/FlowState.qml").write_text(fill("FlowState.qml.in", {"NAME": name}))
    (root / "contents/ui/qmldir").write_text(fill("qmldir.in", {}))
    (root / "contents/ui/config.qml").write_text(fill("config.qml.in", {"NAME": name}))
    (root / "contents/config/main.xml").write_text(fill("main.xml.in", {"NAME": name}))
    (root / "metadata.json").write_text(json.dumps({
        "KPackageStructure": "Plasma/Wallpaper",
        "KPlugin": {"Authors": [{"Name": "TryCoffee"}], "Id": pid, "License": "MIT",
                    "Name": f"{name} Flow", "Icon": "preferences-desktop-wallpaper",
                    "Description": f"The {name} wallpaper, animated: flowing waves and drifting ink"},
        "X-KDE-ParentApp": "org.kde.plasmashell",
    }, indent=4) + "\n")

    # standalone test window: qml build/flow-preview/<pid>.qml [--speed=N]
    prev = ROOT / "build" / "flow-preview"
    prev.mkdir(parents=True, exist_ok=True)
    (prev / f"{pid}.qml").write_text(f"""import QtQuick
import QtQuick.Window
import "../wallpaper-plugins/{pid}/contents/ui"

Window {{
    visible: true
    visibility: Window.FullScreen
    color: "black"
    title: "{name} Flow preview"
    FlowScene {{
        anchors.fill: parent
        speed: {{
            const a = Qt.application.arguments.find(s => s.startsWith("--speed="));
            return a ? Number(a.slice(8)) : 1;
        }}
    }}
}}
""")
    # pause logic on its own: qml build/flow-preview/coverwatch-test.qml (logs covered/windows changes)
    (prev / "coverwatch-test.qml").write_text(f"""import QtQuick
import QtQuick.Window
import "../wallpaper-plugins/{pid}/contents/ui"

Window {{
    visible: true
    width: 360
    height: 120
    title: "CoverWatch test"
    CoverWatch {{
        screenGeometry: Qt.rect(Screen.virtualX, Screen.virtualY, Screen.width, Screen.height)
        onCoveredChanged: console.info("COVER covered=" + covered + " windows=" + windowCount)
        onWindowCountChanged: console.info("COVER windows=" + windowCount + " covered=" + covered)
    }}
}}
""")
    print(f"wallpaper plugin {root}")


if __name__ == "__main__":
    main()
