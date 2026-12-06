#!/usr/bin/env python3
"""Generate Xen and Xen Dark Yakuake skins from palettes.json."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTES = json.loads((ROOT / "palettes.json").read_text())


def hex_rgb_tuple(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def svg(width, height, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        f'<!-- SPDX-FileCopyrightText: 2026 atalhatabak -->\n'
        f'<!-- SPDX-License-Identifier: GPL-3.0-or-later -->\n'
        f'{body}\n</svg>\n'
    )


def build_skin(name, palette):
    dark = name == "XenDark"
    dest = ROOT / "yakuake" / name
    tabs_dir = dest / "tabs"
    title_dir = dest / "title"
    tabs_dir.mkdir(parents=True, exist_ok=True)
    title_dir.mkdir(parents=True, exist_ok=True)

    bg = palette["window"]
    alpha = palette["opacity"]
    surface = "#232a33" if dark else "#dfe4ec"
    surface_alt = "#2b323c" if dark else "#d8dee9"
    accent = palette["accent"]
    border = "#36414f" if dark else "#c3ccd9"
    text = palette["text"]
    muted = palette["muted"]
    close_hover = "#d4878b"
    close_press = "#bd626a"
    on_accent = "#e7ebf0" if dark else "#eceff4"
    tab_active_alpha = min(0.92, alpha + 0.14)
    title_alpha = min(0.88, alpha + 0.06)

    tr, tg, tb = hex_rgb_tuple(text)
    br, bg_g, bb = hex_rgb_tuple(border)

    # Skin icon (32x32)
    (dest / "icon.svg").write_text(svg(32, 32, f'''<rect x="2" y="2" width="28" height="28" rx="7" fill="{bg}" stroke="{border}" stroke-width="1.5"/>
<path d="M9 11L15 16L9 21" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M17 21H23" fill="none" stroke="{text}" stroke-width="2.2" stroke-linecap="round"/>'''))

    # --- TAB BAR (height: 24px, translucent to match Konsole blur) ---
    (tabs_dir / "back_image.svg").write_text(svg(1, 24, f'<rect width="1" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect y="0" width="1" height="1" fill="{border}" fill-opacity="0.6"/>'))
    (tabs_dir / "left_corner.svg").write_text(svg(4, 24, f'<rect width="4" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect y="0" width="4" height="1" fill="{border}" fill-opacity="0.6"/>'))
    (tabs_dir / "right_corner.svg").write_text(svg(4, 24, f'<rect width="4" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect y="0" width="4" height="1" fill="{border}" fill-opacity="0.6"/>'))

    (tabs_dir / "selected_back.svg").write_text(svg(1, 24, f'<rect width="1" height="24" fill="{surface_alt}" fill-opacity="{tab_active_alpha}"/><rect y="0" width="1" height="2" fill="{accent}"/>'))
    (tabs_dir / "selected_left.svg").write_text(svg(6, 24, f'<rect width="6" height="24" fill="{surface_alt}" fill-opacity="{tab_active_alpha}"/><rect y="0" width="6" height="2" fill="{accent}"/>'))
    (tabs_dir / "selected_right.svg").write_text(svg(6, 24, f'<rect width="6" height="24" fill="{surface_alt}" fill-opacity="{tab_active_alpha}"/><rect y="0" width="6" height="2" fill="{accent}"/>'))

    (tabs_dir / "unselected_back.svg").write_text(svg(1, 24, f'<rect width="1" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect y="0" width="1" height="1" fill="{border}" fill-opacity="0.6"/>'))
    (tabs_dir / "unselected_left.svg").write_text(svg(4, 24, f'<rect width="4" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect y="0" width="4" height="1" fill="{border}" fill-opacity="0.6"/>'))
    (tabs_dir / "unselected_right.svg").write_text(svg(4, 24, f'<rect width="4" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect y="0" width="4" height="1" fill="{border}" fill-opacity="0.6"/>'))
    (tabs_dir / "separator.svg").write_text(svg(1, 24, f'<rect width="1" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect y="5" width="1" height="14" fill="{border}" fill-opacity="0.7"/>'))

    (tabs_dir / "lock.svg").write_text(svg(16, 24, f'''<path d="M5 11V9a3 3 0 0 1 6 0v2" fill="none" stroke="{muted}" stroke-width="1.4" stroke-linecap="round"/>
<rect x="4" y="11" width="8" height="6" rx="1.5" fill="none" stroke="{muted}" stroke-width="1.4"/>'''))

    # Plus / Add tab button (24x24)
    (tabs_dir / "add_up.svg").write_text(svg(24, 24, f'''<rect width="24" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect width="24" height="1" fill="{border}" fill-opacity="0.6"/>
<path d="M12 7.5V16.5M7.5 12H16.5" fill="none" stroke="{muted}" stroke-width="1.6" stroke-linecap="round"/>'''))
    (tabs_dir / "add_over.svg").write_text(svg(24, 24, f'''<rect width="24" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect width="24" height="1" fill="{border}" fill-opacity="0.6"/>
<rect x="2" y="3" width="20" height="18" rx="5" fill="{surface_alt}" fill-opacity="0.9"/>
<path d="M12 7.5V16.5M7.5 12H16.5" fill="none" stroke="{text}" stroke-width="1.6" stroke-linecap="round"/>'''))
    (tabs_dir / "add_down.svg").write_text(svg(24, 24, f'''<rect width="24" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect width="24" height="1" fill="{border}" fill-opacity="0.6"/>
<rect x="2" y="3" width="20" height="18" rx="5" fill="{accent}"/>
<path d="M12 7.5V16.5M7.5 12H16.5" fill="none" stroke="{on_accent}" stroke-width="1.6" stroke-linecap="round"/>'''))

    # Minus / Close tab button (24x24)
    (tabs_dir / "close_up.svg").write_text(svg(24, 24, f'''<rect width="24" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect width="24" height="1" fill="{border}" fill-opacity="0.6"/>
<path d="M8.5 8.5L15.5 15.5M15.5 8.5L8.5 15.5" fill="none" stroke="{muted}" stroke-width="1.5" stroke-linecap="round"/>'''))
    (tabs_dir / "close_over.svg").write_text(svg(24, 24, f'''<rect width="24" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect width="24" height="1" fill="{border}" fill-opacity="0.6"/>
<rect x="2" y="3" width="20" height="18" rx="5" fill="{close_hover}"/>
<path d="M8.5 8.5L15.5 15.5M15.5 8.5L8.5 15.5" fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round"/>'''))
    (tabs_dir / "close_down.svg").write_text(svg(24, 24, f'''<rect width="24" height="24" fill="{bg}" fill-opacity="{alpha}"/><rect width="24" height="1" fill="{border}" fill-opacity="0.6"/>
<rect x="2" y="3" width="20" height="18" rx="5" fill="{close_press}"/>
<path d="M8.5 8.5L15.5 15.5M15.5 8.5L8.5 15.5" fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round"/>'''))

    # --- TITLE BAR (bottom bar of Yakuake, height: 28px, translucent) ---
    (title_dir / "back.svg").write_text(svg(1, 28, f'<rect width="1" height="28" fill="{surface}" fill-opacity="{title_alpha}"/><rect y="0" width="1" height="1" fill="{border}" fill-opacity="0.6"/>'))
    (title_dir / "left.svg").write_text(svg(10, 28, f'<path d="M0 0H10V28H8A8 8 0 0 1 0 20Z" fill="{surface}" fill-opacity="{title_alpha}"/><rect width="10" height="1" fill="{border}" fill-opacity="0.6"/>'))
    (title_dir / "right.svg").write_text(svg(10, 28, f'<path d="M0 0H10V20A8 8 0 0 1 2 28H0Z" fill="{surface}" fill-opacity="{title_alpha}"/><rect width="10" height="1" fill="{border}" fill-opacity="0.6"/>'))

    # Title buttons (24x28)
    pin_path = '<path d="M10.5 13.5L14.5 9.5L17 12L13 16Z" fill="currentColor"/><path d="M9.5 12.5L14 17M11.8 14.8L8.2 18.4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>'
    menu_path = '<path d="M7.5 10.5H16.5M7.5 14H16.5M7.5 17.5H16.5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>'
    quit_path = '<path d="M8.5 10.5L15.5 17.5M15.5 10.5L8.5 17.5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>'

    def title_btn(glyph, state, is_close=False):
        pill = ""
        fg = muted
        if state == "over":
            fill = close_hover if is_close else surface_alt
            fg = "#ffffff" if is_close else text
            pill = f'<circle cx="12" cy="14" r="9" fill="{fill}"/>'
        elif state == "down":
            fill = close_press if is_close else accent
            fg = "#ffffff" if is_close else on_accent
            pill = f'<circle cx="12" cy="14" r="9" fill="{fill}"/>'
        return svg(24, 28, f'<rect width="24" height="28" fill="none"/>{pill}<g color="{fg}">{glyph}</g>')

    for btn, glyph, is_close in [("focus", pin_path, False), ("config", menu_path, False), ("quit", quit_path, True)]:
        (title_dir / f"{btn}_up.svg").write_text(title_btn(glyph, "up", is_close))
        (title_dir / f"{btn}_over.svg").write_text(title_btn(glyph, "over", is_close))
        (title_dir / f"{btn}_down.svg").write_text(title_btn(glyph, "down", is_close))

    (dest / "tabs.skin").write_text(f'''[Description]
Skin={palette["name"]}
Author=atalhatabak
Icon=/icon.svg

[Tabs]
x=24
y=0
red={tr}
green={tg}
blue={tb}
separator_image=/tabs/separator.svg
selected_background=/tabs/selected_back.svg
selected_left_corner=/tabs/selected_left.svg
selected_right_corner=/tabs/selected_right.svg
unselected_background=/tabs/unselected_back.svg
unselected_left_corner=/tabs/unselected_left.svg
unselected_right_corner=/tabs/unselected_right.svg
prevent_closing_image=/tabs/lock.svg
prevent_closing_image_x=2
prevent_closing_image_y=0

[Background]
back_image=/tabs/back_image.svg
left_corner=/tabs/left_corner.svg
right_corner=/tabs/right_corner.svg

[PlusButton]
x=0
y=0
up_image=/tabs/add_up.svg
over_image=/tabs/add_over.svg
down_image=/tabs/add_down.svg

[MinusButton]
x=24
y=0
up_image=/tabs/close_up.svg
over_image=/tabs/close_over.svg
down_image=/tabs/close_down.svg
''')

    (dest / "title.skin").write_text(f'''[Description]
Skin={palette["name"]}
Author=atalhatabak
Icon=/icon.svg

[Border]
red={br}
green={bg_g}
blue={bb}
width=1

[Text]
x=16
y=19
red={tr}
green={tg}
blue={tb}
text={palette["name"]}

[Background]
back_image=/title/back.svg
left_corner=/title/left.svg
right_corner=/title/right.svg

[FocusButton]
x=80
y=0
up_image=/title/focus_up.svg
over_image=/title/focus_over.svg
down_image=/title/focus_down.svg

[ConfigButton]
x=54
y=0
up_image=/title/config_up.svg
over_image=/title/config_over.svg
down_image=/title/config_down.svg

[QuitButton]
x=28
y=0
up_image=/title/quit_up.svg
over_image=/title/quit_over.svg
down_image=/title/quit_down.svg
''')

    (dest / "LICENSE.md").write_text('''# Xen Yakuake skin

Copyright 2026 atalhatabak.

Distributed under the GNU General Public License v3.0 or later (GPL-3.0-or-later).
Regenerate with `python3 scripts/render-yakuake.py` from the repository root.
''')


def main():
    for name, palette in PALETTES.items():
        build_skin(name, palette)
    print("Generated Xen and XenDark Yakuake skins.")


if __name__ == "__main__":
    main()
