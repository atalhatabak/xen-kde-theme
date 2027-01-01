#!/usr/bin/env python3
"""Generate the Xen Splash Screen backdrops: the Xen North wallpaper, out of focus."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import numpy
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SIZE = (1920, 1080)


def render(package, images, tint, amount, vignette, gamma=1.0):
    """Blur the wallpaper and blend it towards the theme color, more strongly at the edges."""
    image = Image.open(ROOT / f"wallpapers/XenNorth/contents/{images}/2688x1512.jpg").convert("RGB")
    image = image.resize(SIZE, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(20))
    pixels = numpy.asarray(image, dtype=numpy.float32)
    pixels = 255 * (pixels / 255) ** gamma  # Below 1 lifts the shadows.
    y, x = numpy.mgrid[-1:1:SIZE[1] * 1j, -1:1:SIZE[0] * 1j]
    blend = numpy.clip(amount + vignette * (x * x + y * y) / 2, 0, 1)[..., None]
    color = numpy.array([int(tint[i:i + 2], 16) for i in (1, 3, 5)], dtype=numpy.float32)
    pixels = pixels * (1 - blend) + color * blend
    # A little grain hides the steps an 8-bit image shows in smooth dark gradients.
    pixels += numpy.random.default_rng(1).normal(0, 0.9, SIZE[::-1])[..., None]
    path = ROOT / "plasma/look-and-feel" / package / "contents/splash/images/backdrop.jpg"
    Image.fromarray(numpy.clip(pixels + 0.5, 0, 255).astype(numpy.uint8)).save(path, quality=92, optimize=True)
    print(f"Generated {path.relative_to(ROOT)}")


if __name__ == "__main__":
    render("org.xen.desktop", "images", "#eceff4", 0.52, 0.20, gamma=0.42)
    render("org.xen.dark.desktop", "images_dark", "#11151b", 0.42, 0.40)
