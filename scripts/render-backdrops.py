#!/usr/bin/env python3
"""Generate original blurred ambient backdrops for Xen Splash Screen."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]


def hex_rgb(value):
    h = value.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render_backdrop(path, base_hex, blobs, size=(1920, 1080), blur_radius=120):
    w, h = size
    sw, sh = w // 2, h // 2
    img = Image.new("RGB", (sw, sh), hex_rgb(base_hex))
    overlay = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for cx, cy, rx, ry, color_hex, alpha in blobs:
        r, g, b = hex_rgb(color_hex)
        box = (int((cx - rx) * sw), int((cy - ry) * sh), int((cx + rx) * sw), int((cy + ry) * sh))
        draw.ellipse(box, fill=(r, g, b, int(alpha * 255)))
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    img = img.resize((w, h), Image.Resampling.BICUBIC)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="JPEG", quality=90, optimize=True)


def main():
    light_blobs = [
        (0.18, 0.22, 0.42, 0.48, "#c7d3e0", 0.80),
        (0.82, 0.18, 0.40, 0.45, "#ffffff", 0.85),
        (0.74, 0.80, 0.46, 0.50, "#94a6b8", 0.55),
        (0.24, 0.84, 0.44, 0.46, "#d8dee9", 0.85),
        (0.50, 0.48, 0.36, 0.38, "#eef2f7", 0.65),
    ]
    dark_blobs = [
        (0.20, 0.24, 0.42, 0.48, "#2b3646", 0.85),
        (0.78, 0.22, 0.40, 0.44, "#536578", 0.48),
        (0.72, 0.80, 0.46, 0.50, "#1f2733", 0.90),
        (0.26, 0.82, 0.42, 0.46, "#0d1117", 0.85),
        (0.50, 0.50, 0.34, 0.36, "#3a495a", 0.35),
    ]

    render_backdrop(ROOT / "plasma/look-and-feel/org.xen.desktop/contents/splash/images/backdrop.jpg", "#eceff4", light_blobs)
    render_backdrop(ROOT / "plasma/look-and-feel/org.xen.dark.desktop/contents/splash/images/backdrop.jpg", "#15191f", dark_blobs)
    print("Generated blurred Xen Light and Xen Dark Splash backdrops.")


if __name__ == "__main__":
    main()
