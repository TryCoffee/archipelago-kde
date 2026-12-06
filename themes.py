"""Palette definitions: the single source of truth for every generated file.

Roles (KDE colour-set mapping is in build.py):
  window/window_alt    chrome background (Window set)
  view/view_alt        content areas, list rows (View set)
  button               push buttons, combo boxes (Button set)
  header/header_in     title bar + toolbar, active / inactive window (Header set)
  tooltip              tooltips (Tooltip set)
  comp_*               Complementary set: OSDs, lock/logout screens (always dark)
  fg / fg_dim          normal / inactive text
  accent / on_accent   selection background / text on it
  accent_text          accent-coloured text on view/window (ForegroundActive)
  focus                focus rings and hover outlines (DecorationFocus/Hover)
  accent_alt           Selection BackgroundAlternate (inactive / alternate selection)
  link visited negative neutral positive         semantic text colours
  sel_*                the same semantic colours, readable on the accent
  term                 16 ANSI colours + terminal extras (Ghostty theme)
"""

THEMES = [
    {
        "id": "Basalt",
        "name": "Basalt",
        "blurb": "Neutral graphite with an indigo-violet accent. Calm, low-contrast chrome, crisp text.",
        "dark": True,
        "icons": "Tela-black-dark",
        "window": "#1c1c20", "window_alt": "#232328",
        "view": "#141417", "view_alt": "#19191d",
        "button": "#27272d",
        "header": "#212126", "header_in": "#1c1c20",
        "tooltip": "#232328",
        "comp_bg": "#101013", "comp_alt": "#18181c",
        "fg": "#ececf1", "fg_dim": "#9b9ba8",
        "accent": "#6e5ce6", "on_accent": "#ffffff",
        "accent_text": "#a99bff", "focus": "#6e5ce6", "accent_alt": "#3b3570",
        "link": "#7ab0ff", "visited": "#c49bff",
        "negative": "#ff6b7a", "neutral": "#f5b14c", "positive": "#4fd18b",
        "sel_link": "#ffe08a", "sel_visited": "#e6d6ff",
        "sel_negative": "#ffc2c9", "sel_neutral": "#ffe0a3", "sel_positive": "#b9f5cf",
        "term": {
            "background": "#141417", "foreground": "#ececf1",
            "cursor": "#a99bff", "sel_bg": "#3b3570", "sel_fg": "#ececf1",
            "ansi": ["#2a2a30", "#ff6b7a", "#4fd18b", "#f5b14c", "#7ab0ff", "#b69bff", "#5cd0d6", "#c8c8d2",
                     "#6a6a78", "#ff8f9a", "#7ee2a8", "#ffd07a", "#a3c8ff", "#d0c0ff", "#8ee3e8", "#f4f4f8"],
        },
    },
    {
        "id": "Lunar",
        "name": "Lunar",
        "blurb": "Near-black and monochrome, a white beam for selection and the full spectrum for status colours.",
        "dark": True,
        "icons": "Tela-black-dark",
        "window": "#121214", "window_alt": "#19191c",
        "view": "#0b0b0c", "view_alt": "#111113",
        "button": "#1e1e22",
        "header": "#161619", "header_in": "#121214",
        "tooltip": "#1b1b1f",
        "comp_bg": "#060607", "comp_alt": "#0f0f11",
        "fg": "#f2f2f3", "fg_dim": "#8f8f99",
        "accent": "#e4e4ea", "on_accent": "#0b0b0c",
        "accent_text": "#ffffff", "focus": "#d0d0da", "accent_alt": "#3a3a42",
        "link": "#5aa9ff", "visited": "#b48cff",
        "negative": "#ff5466", "neutral": "#ffb02e", "positive": "#3ee08f",
        "sel_link": "#0b57d0", "sel_visited": "#6b2fd0",
        "sel_negative": "#c0182f", "sel_neutral": "#8a5000", "sel_positive": "#0d7a43",
        "term": {
            "background": "#0b0b0c", "foreground": "#f2f2f3",
            "cursor": "#ffffff", "sel_bg": "#33333a", "sel_fg": "#ffffff",
            "ansi": ["#1e1e22", "#ff5466", "#3ee08f", "#ffe14d", "#5aa9ff", "#b48cff", "#3fd5e8", "#c9c9d1",
                     "#62626c", "#ff8291", "#7cf0b4", "#fff08f", "#94c8ff", "#d4bdff", "#8ae9f4", "#ffffff"],
        },
    },
    {
        "id": "Fjord",
        "name": "Fjord",
        "blurb": "Cool blue-slate with a bright sea-green accent and dark text on selections.",
        "dark": True,
        "icons": "Tela-black-dark",
        "window": "#1b2129", "window_alt": "#212833",
        "view": "#151a21", "view_alt": "#19202a",
        "button": "#252d38",
        "header": "#1f2630", "header_in": "#1b2129",
        "tooltip": "#222a35",
        "comp_bg": "#10141a", "comp_alt": "#171c23",
        "fg": "#e3e9f0", "fg_dim": "#8d9aab",
        "accent": "#5fd4c4", "on_accent": "#0b1a1c",
        "accent_text": "#6fe0d0", "focus": "#5fd4c4", "accent_alt": "#2a5c5a",
        "link": "#6cb6ff", "visited": "#b9a2ff",
        "negative": "#ff7a85", "neutral": "#f2c46d", "positive": "#7bdc8c",
        "sel_link": "#0b4f8a", "sel_visited": "#4b2a9a",
        "sel_negative": "#8a1525", "sel_neutral": "#5e4100", "sel_positive": "#0d5a2a",
        "term": {
            "background": "#151a21", "foreground": "#e3e9f0",
            "cursor": "#5fd4c4", "sel_bg": "#2a3d4d", "sel_fg": "#e3e9f0",
            "ansi": ["#252d38", "#ff7a85", "#7bdc8c", "#f2c46d", "#6cb6ff", "#b9a2ff", "#5fd4c4", "#c5ced9",
                     "#5d6a7c", "#ff9ea6", "#a6ebb2", "#f8da9e", "#9dceff", "#d3c6ff", "#93e6da", "#f0f4f8"],
        },
    },
    {
        "id": "Tungsten",
        "name": "Tungsten",
        "blurb": "Warm espresso darks with an amber filament accent, like a lamp in a dark garage.",
        "dark": True,
        "icons": "Tela-black-dark",
        "window": "#1d1a17", "window_alt": "#24201c",
        "view": "#161412", "view_alt": "#1b1916",
        "button": "#2a251f",
        "header": "#221e1a", "header_in": "#1d1a17",
        "tooltip": "#26221d",
        "comp_bg": "#110f0d", "comp_alt": "#191613",
        "fg": "#f1ebe4", "fg_dim": "#a39a8f",
        "accent": "#f0a03c", "on_accent": "#1a1208",
        "accent_text": "#f6b45e", "focus": "#f0a03c", "accent_alt": "#5a3f1f",
        "link": "#8ab6f0", "visited": "#d1a3e8",
        "negative": "#ff7468", "neutral": "#e8c95a", "positive": "#9ccf6e",
        "sel_link": "#0d3f80", "sel_visited": "#5a1f73",
        "sel_negative": "#8a1408", "sel_neutral": "#4d3a00", "sel_positive": "#2a4d0a",
        "term": {
            "background": "#161412", "foreground": "#f1ebe4",
            "cursor": "#f0a03c", "sel_bg": "#4a3a2a", "sel_fg": "#f1ebe4",
            "ansi": ["#2a251f", "#ff7468", "#9ccf6e", "#e8c95a", "#8ab6f0", "#d1a3e8", "#7fcfc0", "#d6cdc2",
                     "#6b6157", "#ff9b92", "#bde29a", "#f3dc8e", "#b2d0f7", "#e4c6f2", "#a9e2d7", "#faf6f1"],
        },
    },
    {
        "id": "Harbor",
        "name": "Harbor",
        "blurb": "macOS-style: graphite greys, a system-blue accent, traffic-light buttons, a top bar and a dock.",
        "dark": True,
        "icons": "MacTahoe-dark",
        # Parts that differ from the shared defaults in build.py
        "plasma_theme": "MacTahoe-Dark",
        "decoration": {"library": "org.kde.kwin.aurorae", "theme": "__aurorae__svg__MacTahoe-Dark",
                       "BorderSize": "Tiny", "ButtonsOnLeft": "XIA", "ButtonsOnRight": ""},
        "layout": "mac",                     # preview draws the top bar + dock
        "wallpaper": "Harbor",               # built by wallpaper.py
        # Header = the MacTahoe-Dark title bar (#333333 / #242424), so toolbars join it seamlessly
        "window": "#282828", "window_alt": "#2e2e2e",
        "view": "#1e1e1e", "view_alt": "#232323",
        "button": "#3c3c3c",
        "header": "#333333", "header_in": "#242424",
        "tooltip": "#333333",
        "comp_bg": "#161616", "comp_alt": "#1e1e1e",
        "fg": "#f5f5f7", "fg_dim": "#9a9aa0",
        "accent": "#1170e6", "on_accent": "#ffffff",
        "accent_text": "#3d9bff", "focus": "#1170e6", "accent_alt": "#1d3c66",
        "link": "#3d9bff", "visited": "#c77dff",
        "negative": "#ff5f57", "neutral": "#ffbd2e", "positive": "#28c840",
        "sel_link": "#ffe08a", "sel_visited": "#e6d6ff",
        "sel_negative": "#ffd0d5", "sel_neutral": "#ffe0a3", "sel_positive": "#b9f5cf",
        "term": {
            "background": "#1e1e1e", "foreground": "#f5f5f7",
            "cursor": "#3d9bff", "sel_bg": "#1d3c66", "sel_fg": "#f5f5f7",
            "ansi": ["#2c2c2e", "#ff5f57", "#28c840", "#ffbd2e", "#3d9bff", "#c77dff", "#5ac8fa", "#d1d1d6",
                     "#6e6e73", "#ff8a84", "#5fd97a", "#ffd36b", "#74b6ff", "#d9a6ff", "#8ad8fb", "#f5f5f7"],
        },
    },
    {
        "id": "Archipelago",
        "name": "Archipelago",
        "blurb": "macOS shape, Arch soul: Arch blue and logo, line buttons, CPU/RAM/GPU readout, animated wallpaper.",
        "dark": True,
        "icons": "Papirus-Dark",               # no macOS icons: Papirus is the usual choice on Arch
        "plasma_theme": "MacTahoe-Dark",
        # MacTahoe-Dark's decoration recoloured so its title bar = this header (build.py)
        "aurorae_from": "MacTahoe-Dark",
        "buttons": "lines",                  # buttons.py: thin symbols, Arch-blue hover
        "decoration": {"library": "org.kde.kwin.aurorae", "theme": "__aurorae__svg__Archipelago",
                       # buttons on the RIGHT: minimise, maximise, close
                       "BorderSize": "Tiny", "ButtonsOnLeft": "", "ButtonsOnRight": "IAX"},
        "layout": "mac",
        "menu_icon": "archmenulogo-symbolic",
        "topbar_stats": True,                # preview draws the CPU/RAM readout
        "wallpaper": "Archipelago",
        "flow": True,            # + animated plugin local.archipelago.flow (flow.py)
        "window": "#191b20", "window_alt": "#1f2228",
        "view": "#111317", "view_alt": "#16191e",
        "button": "#262a31",
        "header": "#1f2228", "header_in": "#191b20",
        "tooltip": "#1f2228",
        "comp_bg": "#0c0d10", "comp_alt": "#141519",
        "fg": "#e6edf3", "fg_dim": "#8b96a5",
        "accent": "#1793d1", "on_accent": "#06131c",
        "accent_text": "#4cb3ec", "focus": "#1793d1", "accent_alt": "#0f3d57",
        "link": "#4cb3ec", "visited": "#b58cff",
        "negative": "#ff5f57", "neutral": "#ffbd2e", "positive": "#28c840",
        "sel_link": "#062c4a", "sel_visited": "#3b1a73",
        "sel_negative": "#6e0f0b", "sel_neutral": "#4a3300", "sel_positive": "#073d11",
        "term": {
            "background": "#111317", "foreground": "#e6edf3",
            "cursor": "#1793d1", "sel_bg": "#0f3d57", "sel_fg": "#e6edf3",
            "ansi": ["#1f2228", "#ff5f57", "#28c840", "#ffbd2e", "#1793d1", "#b58cff", "#4cd2e0", "#c9d1d9",
                     "#626a75", "#ff8a84", "#5fd97a", "#ffd36b", "#4cb3ec", "#d2b8ff", "#8ae6f0", "#f0f6fc"],
        },
    },
    {
        "id": "Linen",
        "name": "Linen",
        "blurb": "Warm off-white paper with ink-dark text and a cobalt accent. The light one.",
        "dark": False,
        "icons": "Tela-black-light",
        "window": "#f2f1ee", "window_alt": "#e9e8e4",
        "view": "#fbfaf8", "view_alt": "#f4f3f0",
        "button": "#fcfcfa",
        "header": "#e9e8e4", "header_in": "#f2f1ee",
        "tooltip": "#fbfaf8",
        "comp_bg": "#1f2023", "comp_alt": "#2a2b2f",
        "fg": "#1d1d1f", "fg_dim": "#67676d",
        "accent": "#2563eb", "on_accent": "#ffffff",
        "accent_text": "#1d4fd0", "focus": "#2563eb", "accent_alt": "#bcd0fa",
        "link": "#1d4fd0", "visited": "#7b3fc4",
        "negative": "#c62f3e", "neutral": "#a35400", "positive": "#18753f",
        "sel_link": "#ffe08a", "sel_visited": "#e6d6ff",
        "sel_negative": "#ffc2c9", "sel_neutral": "#ffd9a3", "sel_positive": "#b9f5cf",
        # Complementary stays dark (lock/logout screens, OSDs), like Breeze Light.
        "comp_fg": "#f2f1ee", "comp_fg_dim": "#a0a0a8", "comp_accent_text": "#7aa5ff",
        "comp_link": "#7aa5ff", "comp_visited": "#c49bff",
        "comp_negative": "#ff6b7a", "comp_neutral": "#f5b14c", "comp_positive": "#4fd18b",
        "term": {
            "background": "#fbfaf8", "foreground": "#1d1d1f",
            "cursor": "#2563eb", "sel_bg": "#cfdcfb", "sel_fg": "#1d1d1f",
            "ansi": ["#1d1d1f", "#c62f3e", "#1f7a45", "#8a5f00", "#1d4fd0", "#8a3fc4", "#0f7280", "#b9b8b3",
                     "#5b5b61", "#b8222f", "#1a6e3d", "#7a5300", "#2f62e6", "#9a4ed4", "#0b6874", "#e2e1dc"],
        },
    },
]
