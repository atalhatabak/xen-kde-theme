#!/usr/bin/env python3
"""Generate the Xen logo and launcher icons for an unpacked icon archive (see icons/README.md)."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import argparse
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# size: (height, horizontal run, blade width, corner radius). The symbol of the splash screens,
# redrawn for each size so that every corner is on a whole pixel. Scaling one drawing down to
# panel size would blur it.
SHAPES = {
    16: (14, 10, 4, 0),
    22: (18, 14, 6, 0),
    24: (18, 14, 6, 0),
    32: (26, 20, 8, 0.8),
    48: (40, 31, 11, 1.4),
    64: (52, 41, 15, 1.9),
    96: (80, 62, 24, 2.9),
}
COLORS = {
    "Xen": {"text": "#252b33", "front": ("#1d232b", "#4a5a6b"), "back": ("#566a7f", "#8495a7", "#566a7f")},
    "XenDark": {"text": "#e7ebf0", "front": ("#ffffff", "#b4c2d1"), "back": ("#a3b4c5", "#465463", "#8b9db0")},
}


def number(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def blade(points, radius):
    parts = []
    for i, (x, y) in enumerate(points):
        if not radius:
            parts.append(f"{'L' if i else 'M'}{number(x)} {number(y)}")
            continue
        ends = []
        for px, py in (points[i - 1], points[(i + 1) % 4]):
            length = math.hypot(px - x, py - y)
            ends.append(f"{number(x + (px - x) * radius / length)} {number(y + (py - y) * radius / length)}")
        parts.append(f"{'L' if i else 'M'}{ends[0]}Q{number(x)} {number(y)} {ends[1]}")
    return "".join(parts) + "Z"


def logo(size, colors, symbolic=False):
    height, run, width, radius = SHAPES[size]
    left, top = (size - run - width) / 2, (size - height) / 2
    right, bottom = size - left, size - top
    front = blade([(left, top), (left + width, top), (right, bottom), (right - width, bottom)], radius)
    back = blade([(right - width, top), (right, top), (left + width, bottom), (left, bottom)], radius)
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">\n'
            "<!-- SPDX-FileCopyrightText: 2026 atalhatabak -->\n<!-- SPDX-License-Identifier: GPL-3.0-or-later -->\n")
    if symbolic:
        return head + (f'<style type="text/css" id="current-color-scheme">.ColorScheme-Text {{ color:{colors["text"]}; }}</style>\n'
                       f'<path class="ColorScheme-Text" fill="currentColor" fill-opacity="0.5" d="{back}"/>\n'
                       f'<path class="ColorScheme-Text" fill="currentColor" d="{front}"/>\n</svg>\n')

    def gradient(name, x1, x2, stops):
        return (f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="{number(x1)}" y1="{number(top)}" '
                f'x2="{number(x2)}" y2="{number(bottom)}">'
                + "".join(f'<stop offset="{offset}" stop-color="{color}"/>' for offset, color in stops) + "</linearGradient>\n")

    start, middle, end = colors["back"]
    return head + ("<defs>\n"
                   + gradient("xen-back", right - width / 2, left + width / 2, [(0, start), (0.42, middle), (0.58, middle), (1, end)])
                   + gradient("xen-front", left + width / 2, right - width / 2, list(enumerate(colors["front"])))
                   + f'</defs>\n<path fill="url(#xen-back)" d="{back}"/>\n<path fill="url(#xen-front)" d="{front}"/>\n</svg>\n')


def write(path, text):
    path.unlink(missing_ok=True)
    path.write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Directory with the unpacked Xen/ and XenDark/ icon themes")
    args = parser.parse_args()
    for theme, colors in COLORS.items():
        for size in SHAPES:
            places = args.source / theme / "places" / str(size)
            if not places.is_dir():
                parser.error(f"Missing {places}")
            for suffix in ("", "-symbolic"):
                write(places / f"xen-logo{suffix}.svg", logo(size, colors, bool(suffix)))
                alias = places / f"start-here-xen{suffix}.svg"
                alias.unlink(missing_ok=True)
                alias.symlink_to(f"xen-logo{suffix}.svg")
        write(ROOT / "icons" / f"xen-logo-{'dark' if theme == 'XenDark' else 'light'}.svg", logo(96, colors))
    print(f"Generated the Xen logo in {len(SHAPES)} sizes for both themes. Run scripts/repack-icons.py next.")


if __name__ == "__main__":
    main()
