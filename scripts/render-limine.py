#!/usr/bin/env python3
"""Generate the Xen wallpapers for the Limine boot menu."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import runpy
import cairo
import numpy
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SIZE = (2560, 1440)
SCALE = 8.6
PLYMOUTH = runpy.run_path(str(ROOT / "scripts/render-plymouth.py"))


def backdrop(images, tint, amount, vignette, center, gamma):
    """The Xen North wallpaper far out of focus, calmest in the middle where the menu is."""
    image = Image.open(ROOT / f"wallpapers/XenNorth/contents/{images}/2688x1512.jpg").convert("RGB")
    image = image.resize(SIZE, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(46))
    pixels = 255 * (numpy.asarray(image, dtype=numpy.float32) / 255) ** gamma
    y, x = numpy.mgrid[-1:1:SIZE[1] * 1j, -1:1:SIZE[0] * 1j]
    blend = amount + vignette * (x * x + y * y) / 2 + center * numpy.exp(-(x * x * 5 + y * y * 3))
    blend = numpy.clip(blend, 0, 1)[..., None]
    color = numpy.array([int(tint[i:i + 2], 16) for i in (1, 3, 5)], dtype=numpy.float32)
    return pixels * (1 - blend) + color * blend


def symbol(front, back, edge):
    """The Xen symbol as faint glass. A long list of snapshots covers it, so it must never compete with text."""
    width, height = SIZE[0] * 2, SIZE[1] * 2
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    ctx.translate(width / 2, height / 2)
    ctx.scale(2 * SCALE, 2 * SCALE)
    for points, side, (color, strong, weak) in [("BACK", 1, back), ("FRONT", -1, front)]:
        PLYMOUTH["blade"](ctx, PLYMOUTH[points])
        ctx.set_source(PLYMOUTH["gradient"](44 * side, -56, -44 * side, 56, [(0, color, strong), (1, color, weak)]))
        ctx.fill_preserve()
        ctx.set_source(PLYMOUTH["gradient"](44 * side, -56, -44 * side, 56, [(0, color, edge), (0.6, color, 0)]))
        ctx.set_line_width(2 / SCALE)
        ctx.stroke()
    image = Image.frombuffer("RGBa", (width, height), bytes(surface.get_data()), "raw", "BGRa", surface.get_stride(), 1)
    return image.convert("RGBA").resize(SIZE, Image.Resampling.LANCZOS)


def render(name, pixels, overlay):
    layer = numpy.asarray(overlay, dtype=numpy.float32)
    alpha = layer[..., 3:] / 255
    pixels = pixels * (1 - alpha) + layer[..., :3] * alpha
    # A little grain hides the steps an 8-bit image shows in smooth dark gradients.
    pixels += numpy.random.default_rng(1).normal(0, 0.9, SIZE[::-1])[..., None]
    path = ROOT / "limine" / name
    Image.fromarray(numpy.clip(pixels + 0.5, 0, 255).astype(numpy.uint8)).save(path, quality=92, optimize=True)
    print(f"Generated {path.relative_to(ROOT)}")


if __name__ == "__main__":
    render("xen-dark.jpg", backdrop("images_dark", "#11151b", 0.62, 0.30, 0.26, 1.0),
           symbol(("#dfe7ef", 0.15, 0.05), ("#a3b4c5", 0.08, 0.03), 0.22))
    render("xen-light.jpg", backdrop("images", "#eceff4", 0.66, 0.20, 0.20, 0.42),
           symbol(("#4a5a6b", 0.16, 0.06), ("#566a7f", 0.09, 0.04), 0.20))
