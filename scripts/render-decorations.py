#!/usr/bin/env python3
"""Generate Xen's translucent Aurorae frames and minimalist window controls."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTES = json.loads((ROOT / "palettes.json").read_text())
GLYPHS = {
    "close": '<path d="M5 5L13 13M13 5L5 13"/>',
    "maximize": '<path d="M4 11L9 6L14 11"/>',
    "minimize": '<path d="M4 7L9 12L14 7"/>',
    "restore": '<path d="M4 9L9 4L14 9L9 14Z" stroke-linejoin="round"/>',
    "keepabove": '<path d="M4 9L9 4L14 9M4 13L9 8L14 13"/>',
    "keepbelow": '<path d="M4 5L9 10L14 5M4 9L9 14L14 9"/>',
    "shade": '<path d="M4 5H14M4 13L9 8L14 13"/>',
    "alldesktops": '<path d="M6.5 8.5L12 3L15 6L9.5 11.5Z" fill="currentColor"/><path d="M5.5 7.5L10.5 12.5M8 10L3 15"/>',
    "appmenu": '<path d="M3.5 4.5H14.5M3.5 8.5H14.5M3.5 12.5H14.5"/>',
    "help": '<path d="M5 6C5 2.5 13 2.5 13 6C13 9 9 8 9 11.5M9 15H9.5"/>',
}


def buttons(palette, glyph, name):
    states = ["active", "inactive", "hover", "pressed", "hover-inactive", "pressed-inactive", "deactivated", "deactivated-inactive"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="160" height="20" viewBox="0 0 160 20">',
             '<!-- SPDX-FileCopyrightText: 2026 atalhatabak -->',
             '<!-- SPDX-License-Identifier: GPL-3.0-or-later -->']
    for i, state in enumerate(states):
        foreground = palette["muted"] if "inactive" in state or "deactivated" in state else palette["text"]
        background = "none"
        if "hover" in state or "pressed" in state:
            background = ("#bd626a" if "pressed" in state else "#d4878b") if name == "close" else foreground
            foreground = "#ffffff" if name == "close" else palette["window"]
        opacity = ' opacity="0.45"' if "deactivated" in state else ""
        parts += [f'<g id="{state}-center" transform="translate({i * 20},0)"{opacity}>',
                  '<rect width="20" height="20" fill="none"/>',
                  '<g transform="translate(1,1)">',
                  f'<circle cx="9" cy="9" r="9" fill="{background}"/>',
                  f'<g fill="none" color="{foreground}" stroke="{foreground}" stroke-width="1.12" stroke-linecap="round" stroke-linejoin="miter">{glyph}</g>',
                  '</g></g>']
    return "\n".join(parts + ["</svg>\n"])


def frame(palette):
    color, alpha = palette["window"], palette["opacity"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="180" height="90" viewBox="0 0 180 90">',
             '<!-- SPDX-License-Identifier: GPL-3.0-or-later; Copyright 2026 atalhatabak. -->',
             '<defs><linearGradient id="shadow" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#000000" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity="0.22"/></linearGradient>',
             '<radialGradient id="corner" gradientUnits="userSpaceOnUse" cx="18" cy="18" r="18"><stop offset="0.3333" stop-color="#000000" stop-opacity="0.22"/><stop offset="1" stop-color="#000000" stop-opacity="0"/></radialGradient></defs>']
    for prefix, offset, mask in [("decoration", 0, False), ("mask", 90, True)]:
        fill = "#000000" if mask else color
        opacity = 1 if mask else alpha
        parts.append(f'<g transform="translate({offset},0)">')
        parts.append(f'<rect id="{prefix}-center" x="18" y="18" width="40" height="40" fill="{fill}" opacity="{opacity}"/>')
        for edge, transform in [("top", "translate(18,0)"), ("bottom", "translate(58,76) rotate(180)"),
                                ("left", "translate(0,58) rotate(-90)"), ("right", "translate(76,18) rotate(90)")]:
            parts.append(f'<g id="{prefix}-{edge}" transform="{transform}"><rect width="40" height="18" fill="none"/>')
            if not mask:
                parts.append('<rect width="40" height="12" fill="url(#shadow)"/>')
            parts.append(f'<rect y="12" width="40" height="6" fill="{fill}" opacity="{opacity}"/></g>')
        for corner, transform in [("topleft", ""), ("topright", "translate(76,0) scale(-1,1)"),
                                  ("bottomleft", "translate(0,76) scale(1,-1)"), ("bottomright", "translate(76,76) scale(-1,-1)")]:
            parts.append(f'<g id="{prefix}-{corner}" transform="{transform}"><rect width="18" height="18" fill="none"/>')
            if not mask:
                parts.append('<path d="M0 0H18V12A6 6 0 0 0 12 18H0Z" fill="url(#corner)"/>')
            parts.append(f'<path d="M18 12A6 6 0 0 0 12 18H18Z" fill="{fill}" opacity="{opacity}"/></g>')
        parts.append('</g>')
    for edge, x, y, w, h in [("left", 0, 80, 18, 1), ("right", 20, 80, 18, 1), ("top", 40, 80, 1, 18), ("bottom", 42, 80, 1, 18)]:
        parts.append(f'<rect id="hint-{edge}-margin" x="{x}" y="{y}" width="{w}" height="{h}" fill="#ff00ff"/>')
    return "\n".join(parts + ["</svg>\n"])


for name, palette in PALETTES.items():
    dest = ROOT / "aurorae" / name
    dest.mkdir(exist_ok=True)
    for button, glyph in GLYPHS.items():
        (dest / (button + ".svg")).write_text(buttons(palette, glyph, button))
    (dest / "decoration.svgz").write_bytes(gzip.compress(frame(palette).encode(), mtime=0))
    def rgb(key):
        h = palette[key]
        return ",".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))
    (dest / (name + "rc")).write_text(f'''[General]
ActiveTextColor={rgb("text")}
InactiveTextColor={rgb("muted")}
Animation=150
TitleAlignment=Center
TitleVerticalAlignment=Center
UseTextShadow=false
Shadow=false

[Layout]
BorderLeft=0
BorderRight=0
BorderBottom=0
BorderTop=0
ButtonHeight=20
ButtonWidth=20
ButtonMarginTop=0
ButtonSpacing=2
ExplicitButtonSpacer=10
PaddingBottom=12
PaddingLeft=12
PaddingRight=12
PaddingTop=12
TitleEdgeTop=4
TitleEdgeBottom=4
TitleEdgeLeft=6
TitleEdgeRight=6
TitleEdgeTopMaximized=4
TitleEdgeBottomMaximized=4
TitleEdgeLeftMaximized=4
TitleEdgeRightMaximized=4
TitleHeight=20
''')
    metadata = json.loads((dest / "metadata.json").read_text())
    metadata["KPlugin"].update({
        "Version": "1.0",
        "Description": "Minimalist geometric controls with a matching translucent Xen titlebar",
        "License": "GPL-3.0-or-later",
        "Website": "https://github.com/atalhatabak/xen-kde-theme",
        "Authors": [{"Name": "atalhatabak"}],
    })
    (dest / "metadata.json").write_text(json.dumps(metadata, indent=4) + "\n")
    # KPackage reads JSON; the Plasma 6.7 SVG theme provider still reads Desktop Entry metadata.
    (dest / "metadata.desktop").write_text(f'''[Desktop Entry]
Name={palette["name"]}
Comment=Minimalist geometric controls with a matching translucent Xen titlebar
X-KDE-PluginInfo-Name={name}
X-KDE-PluginInfo-Author=atalhatabak
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-Website=https://github.com/atalhatabak/xen-kde-theme
X-KDE-PluginInfo-License=GPL-3.0-or-later
X-KDE-PluginInfo-EnabledByDefault=true
''')
    (dest / "LICENSE.md").write_text('''# Xen window decoration

Copyright 2026 atalhatabak.

Distributed under the GNU General Public License v3.0 or later (GPL-3.0-or-later).
See the bundled COPYING file.

Regenerate with `python3 scripts/render-decorations.py` from the repository root.
''')
    (dest / "COPYING").write_bytes((ROOT / "licenses/GPL-3.0.txt").read_bytes())
print("Generated Xen and Xen Dark frames, controls and discovery metadata.")
