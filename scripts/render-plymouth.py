#!/usr/bin/env python3
"""Generate Xen's minimal Plymouth two-step boot splash theme."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import math
from pathlib import Path
import cairo
from PIL import Image, ImageChops, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "plymouth/xen"
# Plymouth always plays a throbber in 2 seconds at 30 frames per second.
FRAMES = 60
CANVAS = 256
# The Xen symbol: two folded blades in a 120x112 box centered on 0,0. Splash.qml draws the
# same shapes, so the symbol does not change between the boot splash and the login splash.
FRONT = [(-60, -56), (-28, -56), (60, 56), (28, 56)]
BACK = [(28, -56), (60, -56), (-28, 56), (-60, 56)]
CORNER = 4
LINE_Y, LINE_WIDTH = 100, 160


def rgba(hex_color, alpha=1.0):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (alpha,)


def rounded_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def blade(ctx, points):
    """Trace a blade with slightly rounded corners."""
    count = len(points)
    for i, (x, y) in enumerate(points):
        ends = []
        for px, py in (points[i - 1], points[(i + 1) % count]):
            length = math.hypot(px - x, py - y)
            ends.append((x + (px - x) * CORNER / length, y + (py - y) * CORNER / length))
        (ax, ay), (bx, by) = ends
        ctx.line_to(ax, ay) if i else ctx.move_to(ax, ay)
        ctx.curve_to(ax + (x - ax) * 2 / 3, ay + (y - ay) * 2 / 3, bx + (x - bx) * 2 / 3, by + (y - by) * 2 / 3, bx, by)
    ctx.close_path()


def gradient(x0, y0, x1, y1, stops):
    pattern = cairo.LinearGradient(x0, y0, x1, y1)
    for position, color, alpha in stops:
        pattern.add_color_stop_rgba(position, *rgba(color, alpha))
    return pattern


def canvas(draw, size=CANVAS):
    """Draw at 4x around the center and scale down, for clean edges."""
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size * 4, size * 4)
    ctx = cairo.Context(surface)
    ctx.scale(4, 4)
    ctx.translate(size / 2, size / 2)
    draw(ctx)
    surface.flush()
    image = Image.frombuffer("RGBa", (size * 4, size * 4), surface.get_data().tobytes(), "raw", "BGRa", 0, 1)
    return image.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")


def draw_symbol(ctx):
    blade(ctx, BACK)
    ctx.set_source(gradient(44, -56, -44, 56, [(0, "#94a6b8", 1), (0.42, "#3a4653", 1), (0.58, "#3a4653", 1), (1, "#7d90a3", 1)]))
    ctx.fill()
    blade(ctx, FRONT)
    ctx.set_source(gradient(-44, -56, 44, 56, [(0, "#eef2f6", 1), (1, "#a3b3c3", 1)]))
    ctx.fill()


def ease(value):
    value = min(max(value, 0), 1)
    return value * value * (3 - 2 * value)


def pulse(time, start, end):
    """Rise and fall once between start and end."""
    return math.sin(math.pi * min(max((time - start) / (end - start), 0), 1)) ** 2


def draw_light(ctx, time):
    """Light runs down the front blade and up the back one, then spreads along the line."""
    for points, sign, start, strength in ((BACK, -1, 0.14, 0.6), (FRONT, 1, 0.0, 0.95)):
        position = -100 + 200 * ease((time - start) / 0.52)
        x, y = 44 / 56 * position, sign * position
        dx, dy = 44 / 56 * 40, sign * 40
        blade(ctx, points)
        if points is BACK:
            # The front blade covers the back one, so keep the light out from under it.
            ctx.save()
            ctx.clip()
            ctx.rectangle(-CANVAS, -CANVAS, 2 * CANVAS, 2 * CANVAS)
            blade(ctx, FRONT)
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        ctx.set_source(gradient(x - dx, y - dy, x + dx, y + dy,
                                [(0, "#dcebf8", 0), (0.5, "#dcebf8", strength), (1, "#dcebf8", 0)]))
        ctx.fill()
        if points is BACK:
            ctx.restore()

    rounded_rect(ctx, -LINE_WIDTH / 2, LINE_Y - 1, LINE_WIDTH, 2, 1)
    ctx.set_source_rgba(*rgba("#94a6b8", 0.16))
    ctx.fill()
    half = LINE_WIDTH / 2 * ease((time - 0.36) / 0.5)
    if half > 1:
        rounded_rect(ctx, -half, LINE_Y - 1, 2 * half, 2, 1)
        light = pulse(time, 0.36, 1.0)
        ctx.set_source(gradient(-half, 0, half, 0, [(0, "#dbe5ee", 0), (0.5, "#eef4f9", light), (1, "#dbe5ee", 0)]))
        ctx.fill()


def frame(index):
    """The moving part only; Plymouth keeps the symbol itself below it as the watermark."""
    time = index / FRAMES
    symbol = canvas(draw_symbol).getchannel("A")
    glow = symbol.filter(ImageFilter.GaussianBlur(20))
    level = 0.10 + 0.22 * pulse(time, 0.0, 0.85)
    glow = ImageChops.multiply(glow.point(lambda a: round(a * level)), ImageChops.invert(symbol))
    image = Image.new("RGBA", (CANVAS, CANVAS), "#a9c0d6")
    image.putalpha(glow)
    image.alpha_composite(canvas(lambda ctx: draw_light(ctx, time)))
    return image


def draw_entry(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 320, 40)
    ctx = cairo.Context(surface)
    rounded_rect(ctx, 0.5, 0.5, 319, 39, 10)
    ctx.set_source_rgba(*rgba("#1f2630"))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgba("#94a6b8", 0.35))
    ctx.set_line_width(1)
    ctx.stroke()
    surface.write_to_png(str(path))


def draw_bullet(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10)
    ctx = cairo.Context(surface)
    ctx.set_source_rgba(*rgba("#e7ebf0"))
    ctx.arc(5, 5, 3.5, 0, 2 * math.pi)
    ctx.fill()
    surface.write_to_png(str(path))


def draw_lock(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 48, 48)
    ctx = cairo.Context(surface)
    ctx.set_source_rgba(*rgba("#94a6b8"))
    ctx.set_line_width(2)
    ctx.move_to(18.5, 23)
    ctx.line_to(18.5, 19)
    ctx.arc(24, 19, 5.5, math.pi, 0)
    ctx.line_to(29.5, 23)
    ctx.stroke()
    rounded_rect(ctx, 15, 22, 18, 13, 3)
    ctx.fill()
    surface.write_to_png(str(path))


def draw_capslock(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 24, 24)
    ctx = cairo.Context(surface)
    ctx.set_source_rgba(*rgba("#c4ab7c"))
    ctx.set_line_width(2)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(12, 4)
    ctx.line_to(19, 12)
    ctx.line_to(15, 12)
    ctx.line_to(15, 16)
    ctx.line_to(9, 16)
    ctx.line_to(9, 12)
    ctx.line_to(5, 12)
    ctx.close_path()
    ctx.stroke()
    ctx.rectangle(8, 19, 8, 2)
    ctx.fill()
    surface.write_to_png(str(path))


def draw_keyboard(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 24, 24)
    ctx = cairo.Context(surface)
    rounded_rect(ctx, 2, 6, 20, 12, 2.5)
    ctx.set_source_rgba(*rgba("#a6afb9"))
    ctx.set_line_width(1.6)
    ctx.stroke()
    for x in (5, 9, 13, 17):
        ctx.rectangle(x, 9, 2, 2)
    ctx.rectangle(7, 13, 10, 2)
    ctx.fill()
    surface.write_to_png(str(path))


def draw_preview(path, light):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 640, 360)
    ctx = cairo.Context(surface)
    ctx.set_source(gradient(0, 0, 0, 360, [(0, "#11151b", 1), (1, "#181e27", 1)]))
    ctx.paint()
    surface.flush()
    image = Image.frombuffer("RGBA", (640, 360), surface.get_data().tobytes(), "raw", "BGRA", 0, 1)
    for layer in (canvas(draw_symbol), light):
        image.alpha_composite(layer, (320 - CANVAS // 2, 180 - CANVAS // 2))
    image.convert("RGB").save(path, optimize=True)


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    canvas(draw_symbol).save(DEST / "watermark.png", optimize=True)
    for old in DEST.glob("throbber-*.png"):
        old.unlink()
    for i in range(FRAMES):
        frame(i).save(DEST / f"throbber-{i + 1:04d}.png", optimize=True)
    draw_entry(DEST / "entry.png")
    draw_bullet(DEST / "bullet.png")
    draw_lock(DEST / "lock.png")
    draw_capslock(DEST / "capslock.png")
    draw_keyboard(DEST / "keyboard.png")
    draw_preview(DEST / "preview.png", frame(round(FRAMES * 0.42)))

    (DEST / "xen.plymouth").write_text("""[Plymouth Theme]
Name=Xen
Description=Minimal dark boot splash for the Xen KDE Plasma 6 theme
ModuleName=two-step

[two-step]
Font=Sans 12
TitleFont=Sans 18
MonospaceFont=Monospace 11
ImageDir=/usr/share/plymouth/themes/xen
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.7
TitleHorizontalAlignment=.5
TitleVerticalAlignment=.8
HorizontalAlignment=.5
VerticalAlignment=.5
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.5
Transition=none
TransitionDuration=0.0
BackgroundStartColor=0x11151b
BackgroundEndColor=0x181e27
ProgressBarVerticalAlignment=.62
ProgressBarWidth=160
ProgressBarHeight=2
ProgressBarBackgroundColor=0x2b323c
ProgressBarForegroundColor=0xdbe5ee
MessageBelowAnimation=true

[boot-up]
UseEndAnimation=false
UseFirmwareBackground=false

[shutdown]
UseEndAnimation=false
UseFirmwareBackground=false

[reboot]
UseEndAnimation=false
UseFirmwareBackground=false

[updates]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
UseAnimation=false
Title=Installing Updates...
SubTitle=Do not turn off your computer

[system-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
UseAnimation=false
Title=Upgrading System...
SubTitle=Do not turn off your computer

[firmware-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
UseAnimation=false
Title=Upgrading Firmware...
SubTitle=Do not turn off your computer

[system-reset]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
UseAnimation=false
Title=Resetting System...
SubTitle=Do not turn off your computer
""")

    (DEST / "LICENSE.md").write_text("""# Xen Plymouth theme

Copyright 2026 atalhatabak.

Distributed under the GNU General Public License v3.0 or later (GPL-3.0-or-later).
Regenerate with `python3 scripts/render-plymouth.py` from the repository root.
""")
    print(f"Generated Xen Plymouth theme in {DEST.relative_to(ROOT)} ({FRAMES} animation frames + preview).")


if __name__ == "__main__":
    main()
