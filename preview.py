#!/usr/bin/env python3
"""Render a preview of one theme. Run by build.py, never by hand on the live session:
it expects QT_QPA_PLATFORM=offscreen, QT_QPA_PLATFORMTHEME=kde and XDG_CONFIG_HOME
pointing at a throwaway config whose kdeglobals holds the scheme.

The application window is real Qt widgets in the Darkly style with the scheme loaded
the way KDE apps load it. The title bar, desktop and panel are drawn mock-ups in the
scheme's colours (KWin and plasmashell cannot render offscreen).
"""
import json
import re
import sys
from pathlib import Path

from PySide6.QtCore import QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtGui import (QBrush, QColor, QFont, QIcon, QLinearGradient, QPainter,
                           QPainterPath, QPen, QPixmap, QRadialGradient)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox,
                               QFrame, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QMainWindow, QMenu,
                               QProgressBar, QPushButton, QRadioButton, QSlider,
                               QSpinBox, QSplitter, QTabWidget, QToolBar, QTreeWidget,
                               QTreeWidgetItem, QVBoxLayout, QWidget)

t = json.loads(sys.argv[1])
out = sys.argv[2]

app = QApplication(["preview"])
assert app.style().name().lower() == "darkly", f"style is {app.style().name()}, not Darkly"


def icon(*names):
    for n in names:
        i = QIcon.fromTheme(n)
        if not i.isNull():
            return i
    return QIcon()


def message(text, colour, bg):
    f = QLabel(text)
    f.setWordWrap(True)
    c, b = QColor(colour), QColor(bg)
    tint = QColor(
        round(b.red() * 0.82 + c.red() * 0.18),
        round(b.green() * 0.82 + c.green() * 0.18),
        round(b.blue() * 0.82 + c.blue() * 0.18))
    f.setStyleSheet(f"QLabel {{ background: {tint.name()}; border: 1px solid {colour};"
                    f" border-radius: 6px; padding: 7px 10px; color: {t['fg']}; }}")
    return f


# ---------------------------------------------------------------- the window
win = QMainWindow()
win.setAttribute(Qt.WA_DontShowOnScreen)
mb = win.menuBar()
for m in ("File", "Edit", "View", "Go", "Tools", "Help"):
    mb.addMenu(m)

tb = QToolBar()
tb.setIconSize(QSize(22, 22))
for name in ("go-previous", "go-next", "go-up"):
    tb.addAction(icon(name), name)
tb.addSeparator()
crumb = QLineEdit("~/projects/archipelago-kde")
crumb.setMinimumWidth(420)
tb.addWidget(crumb)
spacer = QWidget()
spacer.setSizePolicy(spacer.sizePolicy().horizontalPolicy().Expanding,
                     spacer.sizePolicy().verticalPolicy().Preferred)
tb.addWidget(spacer)
for name in ("view-list-icons", "view-list-details", "edit-find", "view-split-left-right",
             "application-menu"):
    tb.addAction(icon(name), name)
win.addToolBar(tb)

places = QListWidget()
places.setIconSize(QSize(18, 18))
places.setFrameShape(QFrame.NoFrame)
for ic, label in (("user-home", "Home"), ("user-desktop", "Desktop"),
                  ("folder-documents", "Documents"), ("folder-download", "Downloads"),
                  ("folder-pictures", "Pictures"), ("folder-music", "Music"),
                  ("folder-videos", "Videos"), ("user-trash", "Trash"),
                  ("folder-network", "Network"), ("drive-harddisk", "Data (1 TB)")):
    QListWidgetItem(icon(ic), label, places)
places.setCurrentRow(2)
places.setFixedWidth(190)

tree = QTreeWidget()
tree.setHeaderLabels(["Name", "Size", "Modified", "Type"])
tree.setAlternatingRowColors(True)
tree.setRootIsDecorated(False)
tree.setIconSize(QSize(18, 18))
tree.setSelectionMode(QAbstractItemView.SingleSelection)
rows = [
    ("folder", "build", "5 items", "Today 18:22", "Folder"),
    ("folder", "previews", "5 items", "Today 18:22", "Folder"),
    ("text-x-python", "build.py", "9.4 KiB", "Today 18:20", "Python script"),
    ("text-x-python", "themes.py", "7.1 KiB", "Today 18:19", "Python script"),
    ("text-x-python", "preview.py", "8.8 KiB", "Today 18:21", "Python script"),
    ("text-markdown", "README.md", "3.2 KiB", "Today 18:30", "Markdown"),
    ("image-png", "Basalt.png", "412.0 KiB", "Today 18:22", "PNG image"),
    ("application-pdf", "palette-notes.pdf", "88.3 KiB", "Yesterday", "PDF document"),
    ("application-x-shellscript", "install.sh", "1.6 KiB", "Today 18:25", "Shell script"),
    ("text-plain", "contrast-report.md", "2.9 KiB", "Today 18:22", "Markdown"),
]
for ic, *cols in rows:
    it = QTreeWidgetItem(tree, cols)
    it.setIcon(0, icon(ic, "text-x-generic"))
tree.setCurrentItem(tree.topLevelItem(3))
for i, w in enumerate((250, 90, 120)):
    tree.setColumnWidth(i, w)

tabs = QTabWidget()
tabs.setDocumentMode(True)
tabs.addTab(tree, icon("folder"), "archipelago-kde")
tabs.addTab(QWidget(), icon("folder-download"), "Downloads")
tabs.addTab(QWidget(), icon("folder-pictures"), "Wallpapers")

side = QGroupBox("Appearance")
form = QVBoxLayout(side)
form.setSpacing(9)
combo = QComboBox()
combo.addItems([t["name"], "Breeze Dark"])
form.addWidget(QLabel("Colour scheme"))
form.addWidget(combo)
search = QLineEdit()
search.setPlaceholderText("Search settings…")
search.setClearButtonEnabled(True)
form.addWidget(search)
c1 = QCheckBox("Blur behind panels")
c1.setChecked(True)
form.addWidget(c1)
form.addWidget(QCheckBox("Reduce animations"))
r1, r2 = QRadioButton("Rounded corners"), QRadioButton("Square corners")
r1.setChecked(True)
form.addWidget(r1)
form.addWidget(r2)
sl = QSlider(Qt.Horizontal)
sl.setValue(62)
form.addWidget(QLabel("Panel opacity"))
form.addWidget(sl)
pb = QProgressBar()
pb.setValue(68)
form.addWidget(pb)
sp = QSpinBox()
sp.setValue(46)
sp.setSuffix(" px")
form.addWidget(sp)
link = QLabel(f'<a href="#" style="color:{t["link"]}">Get new global themes…</a>')
form.addWidget(link)
form.addWidget(message("Theme applied. Log out to update the splash screen.",
                       t["positive"], t["window"]))
form.addWidget(message("Could not reach the update server.", t["negative"], t["window"]))
form.addStretch(1)
btns = QHBoxLayout()
reset = QPushButton(icon("edit-undo"), "Reset")
reset.setEnabled(False)
apply_ = QPushButton(icon("dialog-ok-apply"), "Apply")
apply_.setDefault(True)
btns.addWidget(reset)
btns.addStretch(1)
btns.addWidget(QPushButton(icon("dialog-cancel"), "Cancel"))
btns.addWidget(apply_)
form.addLayout(btns)
side.setFixedWidth(300)

right = QWidget()
rl = QHBoxLayout(right)
rl.setContentsMargins(0, 0, 8, 8)
rl.addWidget(tabs, 1)
rl.addWidget(side)

split = QSplitter()
split.addWidget(places)
split.addWidget(right)
split.setStretchFactor(1, 1)
win.setCentralWidget(split)
win.statusBar().showMessage("10 items (2 folders, 8 files)  ·  120 GB free")

MAC = t.get("layout") == "mac"
# The top bar as the theme really ships it (layouts/local.<id>.menubar, the bar apply-mac.sh
# loads): a global menu only if that layout has the applet. Otherwise menus stay in the window.
BAR_LAYOUT = Path(__file__).parent / "layouts" / f"local.{t['id'].lower()}.menubar" / "contents" / "layout.js"
assert not MAC or BAR_LAYOUT.is_file(), f"no top-bar layout {BAR_LAYOUT}"
GLOBAL_MENU = MAC and "org.kde.plasma.appmenu" in BAR_LAYOUT.read_text()


def read_bar(path):
    """The config the layout script writes for each named widget ("var x = panel.addWidget(...)"):
    {plugin: {group: {key: value}}}. The bars use each plugin once."""
    src = path.read_text()
    plugin = {m[1]: m[2] for m in re.finditer(r'var (\w+) = panel\.addWidget\("([\w.]+)"\)', src)}
    group, widgets = {}, {}
    for line in src.splitlines():
        if m := re.match(r'\s*(\w+)\.currentConfigGroup = \["(\w+)"\];', line):
            group[m[1]] = m[2]
        elif (m := re.match(r'\s*(\w+)\.writeConfig\("([^"]+)", (.+?)\);', line)) and m[1] in plugin:
            raw = m[3].strip()
            value = raw[1:-1] if raw.startswith("'") else json.loads(raw)
            widgets.setdefault(plugin[m[1]], {}).setdefault(group.get(m[1], "General"), {})[m[2]] = value
    return widgets


BAR = read_bar(BAR_LAYOUT) if MAC else {}
WIN_W, WIN_H, TITLE_H = (1240, 700, 30) if MAC else (1380, 790, 34)
if GLOBAL_MENU:
    mb.hide()          # the global menu in the top bar shows it
elif MAC:
    WIN_H += mb.sizeHint().height()  # the window's own menu bar: the content keeps its height
win.resize(WIN_W, WIN_H - TITLE_H)
win.show()
app.processEvents()
win_px = win.grab()

menu = QMenu()
menu.setAttribute(Qt.WA_DontShowOnScreen)
acts = [menu.addAction(icon("document-open"), "Open"),
        menu.addAction(icon("document-open-folder"), "Open Containing Folder")]
menu.addSeparator()
active = menu.addAction(icon("edit-copy"), "Copy")
active.setShortcut("Ctrl+C")
menu.addAction(icon("edit-cut"), "Cut").setShortcut("Ctrl+X")
menu.addAction(icon("edit-rename"), "Rename…").setShortcut("F2")
menu.addSeparator()
menu.addMenu(icon("document-share"), "Share")
menu.addAction(icon("user-trash"), "Move to Trash").setShortcut("Del")
dis = menu.addAction(icon("document-properties"), "Properties")
dis.setEnabled(False)
menu.show()
menu.setActiveAction(active)
app.processEvents()
menu_px = menu.grab()


# ---------------------------------------------------------------- compose
W, H = 1600, 1000
canvas = QPixmap(W, H)
p = QPainter(canvas)
p.setRenderHint(QPainter.Antialiasing)

def compose_default():

    # desktop: theme-tinted gradient (stands in for the wallpaper)
    g = QLinearGradient(0, 0, W, H)
    g.setColorAt(0, QColor(t["comp_bg"]) if t["dark"] else QColor("#e6e8ec"))
    g.setColorAt(1, QColor(t["view"]) if t["dark"] else QColor("#c9cfd9"))
    p.fillRect(0, 0, W, H, g)
    glow = QRadialGradient(QPointF(W * 0.78, H * 0.18), W * 0.55)
    a = QColor(t["accent"])
    a.setAlpha(70 if t["dark"] else 90)
    glow.setColorAt(0, a)
    a.setAlpha(0)
    glow.setColorAt(1, a)
    p.fillRect(0, 0, W, H, glow)

    wx, wy = (W - WIN_W) // 2, 48
    radius = 10
    # soft shadow
    for i in range(18, 0, -1):
        c = QColor(0, 0, 0, 7 if t["dark"] else 5)
        p.setBrush(c)
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(wx - i, wy - i + 6, WIN_W + 2 * i, WIN_H + 2 * i), radius + i, radius + i)

    clip = QPainterPath()
    clip.addRoundedRect(QRectF(wx, wy, WIN_W, WIN_H), radius, radius)
    p.save()
    p.setClipPath(clip)
    # title bar (Header colours, title centred as Darkly draws it)
    p.fillRect(QRect(wx, wy, WIN_W, TITLE_H), QColor(t["header"]))
    p.drawPixmap(wx, wy + TITLE_H, win_px)
    p.restore()
    p.setPen(QColor(t["fg"]))
    f = QFont(app.font())
    f.setBold(True)
    p.setFont(f)
    p.drawText(QRect(wx, wy, WIN_W, TITLE_H), Qt.AlignCenter, "archipelago-kde — Dolphin")
    icon("system-file-manager", "folder").paint(p, QRect(wx + 10, wy + 7, 20, 20))
    # window buttons
    bx = wx + WIN_W - 30
    for kind in ("close", "max", "min"):
        centre = QPointF(bx, wy + TITLE_H / 2)
        if kind == "close":
            p.setBrush(QColor(t["negative"]))
            p.setPen(Qt.NoPen)
            p.drawEllipse(centre, 9, 9)
            pen = QPen(QColor(t["view"]), 1.6)
        else:
            p.setBrush(Qt.NoBrush)
            pen = QPen(QColor(t["fg"]), 1.6)
        p.setPen(pen)
        if kind == "close":
            p.drawLine(centre + QPointF(-3.5, -3.5), centre + QPointF(3.5, 3.5))
            p.drawLine(centre + QPointF(3.5, -3.5), centre + QPointF(-3.5, 3.5))
        elif kind == "max":
            p.drawPolyline([centre + QPointF(-4, 2), centre + QPointF(0, -2), centre + QPointF(4, 2)])
        else:
            p.drawPolyline([centre + QPointF(-4, -2), centre + QPointF(0, 2), centre + QPointF(4, -2)])
        bx -= 30
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(255, 255, 255, 18) if t["dark"] else QColor(0, 0, 0, 30), 1))
    p.drawRoundedRect(QRectF(wx + 0.5, wy + 0.5, WIN_W - 1, WIN_H - 1), radius, radius)

    # context menu, as if opened on the selected file
    p.drawPixmap(wx + 520, wy + 250, menu_px)

    # floating panel (Breeze Plasma style takes the Window colours)
    ph, margin = 46, 10
    panel = QRectF(margin, H - ph - margin, W - 2 * margin, ph)
    pc = QColor(t["window"])
    pc.setAlpha(238)
    p.setBrush(pc)
    p.setPen(QPen(QColor(255, 255, 255, 20) if t["dark"] else QColor(0, 0, 0, 28), 1))
    p.drawRoundedRect(panel, 12, 12)
    x = panel.left() + 12
    cy = panel.top() + (ph - 28) / 2
    for i, names in enumerate((("start-here-kde", "start-here"), ("system-file-manager", "folder"),
                               ("utilities-terminal",), ("internet-web-browser", "web-browser"),
                               ("applications-graphics",), ("preferences-system",))):
        icon(*names).paint(p, QRect(int(x), int(cy), 28, 28))
        if i == 1:   # the active task
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t["focus"]))
            p.drawRoundedRect(QRectF(x + 4, panel.bottom() - 5, 20, 3), 1.5, 1.5)
        x += 44 if i else 56
    p.setPen(QColor(t["fg"]))
    p.setFont(app.font())
    p.drawText(QRectF(panel.right() - 130, panel.top(), 118, ph / 2 + 4),
               Qt.AlignRight | Qt.AlignBottom, "18:30")
    p.setPen(QColor(t["fg_dim"]))
    p.drawText(QRectF(panel.right() - 130, panel.top() + ph / 2 + 2, 118, ph / 2 - 2),
               Qt.AlignRight | Qt.AlignTop, "4.12.2026")
    sx = panel.right() - 150
    for names in (("audio-volume-high",), ("network-wireless", "network-wired"),
                  ("bluetooth-active", "bluetooth"), ("notifications",)):
        icon(*names).paint(p, QRect(int(sx - 22), int(panel.top() + (ph - 22) / 2), 22, 22))
        sx -= 34

    # label
    p.setPen(QColor(t["fg"]))
    f = QFont(app.font())
    f.setPointSize(20)
    f.setBold(True)
    p.setFont(f)
    p.drawText(QRectF(wx, H - ph - margin - 96, WIN_W, 40), Qt.AlignLeft | Qt.AlignVCenter, t["name"])
    f.setPointSize(11)
    f.setBold(False)
    p.setFont(f)
    p.setPen(QColor(t["fg_dim"]))
    room = WIN_W - 6 * 34 - 24
    p.drawText(QRectF(wx, H - ph - margin - 60, room, 30), Qt.AlignLeft | Qt.AlignVCenter,
               p.fontMetrics().elidedText(t["blurb"], Qt.ElideRight, room))
    # swatches
    sx = wx + WIN_W
    for key in ("positive", "neutral", "negative", "visited", "link", "focus", "accent"):
        sx -= 34
        p.setBrush(QColor(t[key]))
        p.setPen(QPen(QColor(t["fg_dim"]), 1))
        p.drawEllipse(QPointF(sx, H - ph - margin - 60), 12, 12)

def compose_mac():
    """Harbor and Archipelago: the real wallpaper, a top bar (with the global menu only where
    the theme's real bar has one), the title-bar buttons, a dock."""
    wp = QPixmap(t["wallpaper_image"]).scaled(W, H, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    p.drawPixmap(-(wp.width() - W) // 2, -(wp.height() - H) // 2, wp)

    # top bar: translucent, full width
    bar_h = 28
    p.fillRect(QRect(0, 0, W, bar_h), QColor(22, 22, 24, 175))
    p.fillRect(QRect(0, bar_h - 1, W, 1), QColor(255, 255, 255, 22))
    QIcon(str(__import__("pathlib").Path(__file__).parent / f"assets/{t.get('menu_icon', 'harbormenulogo-symbolic')}.svg")).paint(
        p, QRect(16, (bar_h - 16) // 2, 16, 16))
    p.setPen(QColor(t["fg"]))
    if GLOBAL_MENU:                     # the active app's name and menus, as the appmenu applet shows them
        f = QFont(app.font())
        f.setBold(True)
        p.setFont(f)
        x = 48
        p.drawText(QRectF(x, 0, 200, bar_h), Qt.AlignVCenter | Qt.AlignLeft, "Dolphin")
        x += p.fontMetrics().horizontalAdvance("Dolphin") + 22
        p.setFont(app.font())
        for m in ("File", "Edit", "View", "Go", "Tools", "Settings", "Help"):
            p.drawText(QRectF(x, 0, 200, bar_h), Qt.AlignVCenter | Qt.AlignLeft, m)
            x += p.fontMetrics().horizontalAdvance(m) + 20
    p.setFont(app.font())
    # the clock (date beside the time), in the font its layout sets, if it sets one
    clock_cfg = BAR.get("org.kde.plasma.digitalclock", {}).get("Appearance", {})
    if clock_cfg.get("autoFontAndSize") is False and clock_cfg.get("fontFamily"):
        p.setFont(QFont(clock_cfg["fontFamily"], int(clock_cfg.get("fontSize", 10))))
    clock = "Fri 4 Dec  18:30"
    cw = p.fontMetrics().horizontalAdvance(clock)
    p.drawText(QRectF(W - 16 - cw, 0, cw, bar_h), Qt.AlignVCenter | Qt.AlignRight, clock)
    p.setFont(app.font())
    sx = W - 16 - cw - 18
    tray = (("audio-volume-high-symbolic", "audio-volume-high"),
            ("network-wired-symbolic", "network-wired"),
            ("bluetooth-active-symbolic", "bluetooth-active"),
            ("notifications-symbolic", "notifications"))
    stats = BAR.get("org.kde.plasma.systemmonitor")
    if stats:
        # System Monitor's text-only face, as it lays itself out on a live bar (measured 1:1): per
        # sensor a 4x16 marker in the sensor's colour (none at alpha 0), the label 10 px from the
        # item's start, a percentage right-aligned in a 52 px column (in the same font: the face
        # reserves more than "100.0%" needs), other values just after the label; 11 px between items;
        # 21 px to the first tray icon. Sample values, English formatting.
        sample = {"cpu/all/usage": "7.4%", "memory/physical/usedPercent": "38.2%", "usage": "23%",
                  "temperature": "40 °C"}
        fm = p.fontMetrics()
        items = []
        for sid in json.loads(stats["Sensors"]["highPrioritySensorIds"]):
            value = sample.get(sid) or sample[sid.rsplit("/", 1)[-1]]
            label = stats.get("SensorLabels", {}).get(sid, sid)
            rgba = [int(c) for c in stats.get("SensorColors", {}).get(sid, "255,255,255").split(",")]
            col_w = 52 if value.endswith("%") else 3 + fm.horizontalAdvance(value)
            items.append((label, value, rgba, 10 + fm.horizontalAdvance(label) + col_w, col_w))
        x = sx - 16 - (len(tray) - 1) * 28 - 21 - sum(i[3] for i in items) - 11 * (len(items) - 1)
        p.setPen(QColor(t["fg"]))
        for label, value, rgba, w, col_w in items:
            if len(rgba) < 4 or rgba[3] > 0:
                p.fillRect(QRectF(x, (bar_h - 16) / 2, 4, 16), QColor(*rgba))
            p.drawText(QRectF(x + 10, 0, w - 10 - col_w, bar_h), Qt.AlignVCenter | Qt.AlignLeft, label)
            p.drawText(QRectF(x + w - col_w, 0, col_w, bar_h), Qt.AlignVCenter | Qt.AlignRight, value)
            x += w + 11
    for names in tray:
        icon(*names).paint(p, QRect(sx - 16, (bar_h - 16) // 2, 16, 16))
        sx -= 28

    # window, traffic lights on the left
    wx, wy = (W - WIN_W) // 2, 58
    radius = 12
    for i in range(22, 0, -1):
        p.setBrush(QColor(0, 0, 0, 8))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(wx - i, wy - i + 10, WIN_W + 2 * i, WIN_H + 2 * i), radius + i, radius + i)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(wx, wy, WIN_W, WIN_H), radius, radius)
    p.save()
    p.setClipPath(clip)
    p.fillRect(QRect(wx, wy, WIN_W, TITLE_H), QColor(t["header"]))
    p.drawPixmap(wx, wy + TITLE_H, win_px)
    p.restore()
    # traffic lights where the theme puts them (KWin letters: X close, I minimise, A maximise)
    lights = {"X": "#ff5f57", "I": "#febc2e", "A": "#28c840"}
    deco = t.get("decoration", {})
    left, right = deco.get("ButtonsOnLeft", "XIA"), deco.get("ButtonsOnRight", "")
    spots = [(wx + 20 + n * 22, ch) for n, ch in enumerate(left)]
    spots += [(wx + WIN_W - 20 - (len(right) - 1 - n) * 22, ch) for n, ch in enumerate(right)]
    # themes with generated buttons (buttons.py): draw the real ones, from the decoration build.py made
    btn_dir = __import__("pathlib").Path(__file__).resolve().parent / "build" / "aurorae" / t["id"]
    btn_files = {"X": "close.svg", "I": "minimize.svg", "A": "maximize.svg"}
    for cx, ch in spots:
        svg = btn_dir / btn_files.get(ch, "-")
        if t.get("buttons") and svg.exists():
            QSvgRenderer(str(svg)).render(p, "active-center", QRectF(cx - 8, wy + TITLE_H / 2 - 8, 16, 16))
        elif ch in lights:
            p.setBrush(QColor(lights[ch]))
            p.setPen(QPen(QColor(0, 0, 0, 60), 0.8))
            p.drawEllipse(QPointF(cx, wy + TITLE_H / 2), 6.5, 6.5)
    f = QFont(app.font())
    f.setBold(True)
    p.setFont(f)
    p.setPen(QColor(t["fg"]))
    p.drawText(QRect(wx, wy, WIN_W, TITLE_H), Qt.AlignCenter, "archipelago-kde")
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(255, 255, 255, 26), 1))
    p.drawRoundedRect(QRectF(wx + 0.5, wy + 0.5, WIN_W - 1, WIN_H - 1), radius, radius)
    p.drawPixmap(wx + 470, wy + 230, menu_px)

    # dock: centred, floating, translucent
    apps = [("applications-all",), ("org.kde.dolphin", "system-file-manager"),
            ("firefox", "internet-web-browser"), ("org.kde.konsole", "utilities-terminal"),
            ("org.kde.kate", "accessories-text-editor"), ("thunderbird", "internet-mail"),
            ("org.kde.elisa", "multimedia-audio-player"), ("org.kde.gwenview", "image-viewer"),
            ("steam",), ("org.kde.discover", "plasmadiscover"),
            ("systemsettings", "preferences-system"), None, ("user-trash",)]
    running = {1, 2, 3, 6, 7, 9}
    isz, gap, pad = 48, 10, 10
    n_icons = sum(1 for a in apps if a)
    dw = pad * 2 + n_icons * isz + (n_icons - 1) * gap + 16
    dh = isz + 2 * pad + 4
    dx, dy = (W - dw) / 2, H - dh - 12
    p.setBrush(QColor(40, 40, 44, 150))
    p.setPen(QPen(QColor(255, 255, 255, 34), 1))
    p.drawRoundedRect(QRectF(dx, dy, dw, dh), 18, 18)
    x = dx + pad
    for n, names in enumerate(apps):
        if names is None:
            p.fillRect(QRectF(x + 2, dy + 12, 1, dh - 24), QColor(255, 255, 255, 50))
            x += 16 - gap + 4
            continue
        ic = QIcon(names[0]) if names[0].startswith("/") else icon(*names)
        ic.paint(p, QRect(int(x), int(dy + pad), isz, isz))
        if n in running:
            p.setBrush(QColor(t["fg"]))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(x + isz / 2, dy + dh - 5), 2, 2)
        x += isz + gap

    # label
    f = QFont(app.font())
    f.setPointSize(20)
    f.setBold(True)
    p.setFont(f)
    p.setPen(QColor(t["fg"]))
    ly = wy + WIN_H + 26
    p.drawText(QRectF(wx, ly, WIN_W, 40), Qt.AlignLeft | Qt.AlignVCenter, t["name"])
    f.setPointSize(11)
    f.setBold(False)
    p.setFont(f)
    p.setPen(QColor(t["fg_dim"]))
    room = WIN_W - 6 * 34 - 24
    p.drawText(QRectF(wx, ly + 36, room, 30), Qt.AlignLeft | Qt.AlignVCenter,
               p.fontMetrics().elidedText(t["blurb"], Qt.ElideRight, room))
    sx = wx + WIN_W
    for key in ("positive", "neutral", "negative", "visited", "link", "accent"):
        sx -= 34
        p.setBrush(QColor(t[key]))
        p.setPen(QPen(QColor(t["fg_dim"]), 1))
        p.drawEllipse(QPointF(sx, ly + 36 + 15), 12, 12)

if MAC:
    compose_mac()
else:
    compose_default()
p.end()
canvas.save(out)
print(f"preview {out}: style={app.style().name()} icons={QIcon.themeName()} "
      f"font={app.font().family()} {app.font().pointSize()}pt")
