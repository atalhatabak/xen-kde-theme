#!/usr/bin/env python3
"""Generate Xen's minimal Plymouth two-step boot splash theme."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import math
from pathlib import Path
import cairo

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "plymouth/xen"
FRAMES = 36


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


def draw_wordmark(ctx, ox, oy, scale=1.0):
    ctx.save()
    ctx.translate(ox, oy)
    ctx.scale(scale, scale)
    ctx.set_source_rgba(*rgba("#e7ebf0"))
    ctx.set_line_width(5.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # X
    ctx.move_to(28, 16)
    ctx.line_to(68, 56)
    ctx.move_to(68, 16)
    ctx.line_to(28, 56)
    # E
    ctx.move_to(138, 16)
    ctx.line_to(102, 16)
    ctx.line_to(102, 56)
    ctx.line_to(138, 56)
    ctx.move_to(102, 36)
    ctx.line_to(131, 36)
    # N
    ctx.move_to(172, 56)
    ctx.line_to(172, 16)
    ctx.line_to(212, 56)
    ctx.line_to(212, 16)
    ctx.stroke()
    ctx.restore()


def draw_watermark(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 280, 108)
    ctx = cairo.Context(surface)
    rounded_rect(ctx, 4, 4, 272, 100, 22)
    ctx.set_source_rgba(*rgba("#2b323c", 0.72))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgba("#94a6b8", 0.28))
    ctx.set_line_width(1.5)
    ctx.stroke()
    draw_wordmark(ctx, 20, 18, 1.0)
    surface.write_to_png(str(path))


def draw_throbber_frame(path, index):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 48, 48)
    ctx = cairo.Context(surface)
    ctx.set_line_width(3.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    ctx.set_source_rgba(*rgba("#94a6b8", 0.2))
    ctx.arc(24, 24, 18, 0, 2 * math.pi)
    ctx.stroke()

    start = (index / FRAMES) * 2 * math.pi - math.pi / 2
    ctx.set_source_rgba(*rgba("#94a6b8", 0.95))
    ctx.arc(24, 24, 18, start, start + math.pi * 0.55)
    ctx.stroke()
    surface.write_to_png(str(path))


def draw_entry(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 320, 40)
    ctx = cairo.Context(surface)
    rounded_rect(ctx, 1, 1, 318, 38, 10)
    ctx.set_source_rgba(*rgba("#2b323c", 0.95))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgba("#94a6b8", 0.45))
    ctx.set_line_width(1.5)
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
    ctx.set_source_rgba(*rgba("#e7ebf0"))
    ctx.set_line_width(3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(24, 19, 8, math.pi, 0)
    ctx.line_to(32, 23)
    ctx.move_to(16, 19)
    ctx.line_to(16, 23)
    ctx.stroke()
    rounded_rect(ctx, 12, 23, 24, 18, 4)
    ctx.set_source_rgba(*rgba("#2b323c"))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgba("#e7ebf0"))
    ctx.set_line_width(2.5)
    ctx.stroke()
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


def draw_preview(path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 640, 360)
    ctx = cairo.Context(surface)
    grad = cairo.LinearGradient(0, 0, 0, 360)
    grad.add_color_stop_rgba(0, *rgba("#11151b"))
    grad.add_color_stop_rgba(1, *rgba("#1e2632"))
    ctx.set_source(grad)
    ctx.paint()

    rounded_rect(ctx, 200, 108, 240, 92, 20)
    ctx.set_source_rgba(*rgba("#2b323c", 0.72))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgba("#94a6b8", 0.28))
    ctx.set_line_width(1.5)
    ctx.stroke()
    draw_wordmark(ctx, 224, 124, 0.8)

    ctx.set_line_width(3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*rgba("#94a6b8", 0.22))
    ctx.arc(320, 248, 14, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_source_rgba(*rgba("#94a6b8", 0.95))
    ctx.arc(320, 248, 14, -math.pi / 2, 0.2)
    ctx.stroke()
    surface.write_to_png(str(path))


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    draw_watermark(DEST / "watermark.png")
    for i in range(FRAMES):
        draw_throbber_frame(DEST / f"throbber-{i + 1:04d}.png", i)
    draw_entry(DEST / "entry.png")
    draw_bullet(DEST / "bullet.png")
    draw_lock(DEST / "lock.png")
    draw_capslock(DEST / "capslock.png")
    draw_keyboard(DEST / "keyboard.png")
    draw_preview(DEST / "preview.png")

    (DEST / "xen.plymouth").write_text("""[Plymouth Theme]
Name=Xen
Description=Minimal dark boot splash for the Xen KDE Plasma 6 theme
ModuleName=two-step

[two-step]
Font=Sans 12
TitleFont=Sans 24
MonospaceFont=Monospace 11
ImageDir=/usr/share/plymouth/themes/xen
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.382
TitleHorizontalAlignment=.5
TitleVerticalAlignment=.382
HorizontalAlignment=.5
VerticalAlignment=.68
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.44
Transition=none
TransitionDuration=0.0
BackgroundStartColor=0x11151b
BackgroundEndColor=0x1e2632
ProgressBarBackgroundColor=0x2b323c
ProgressBarForegroundColor=0x94a6b8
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
Title=Installing Updates...
SubTitle=Do not turn off your computer

[system-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading System...
SubTitle=Do not turn off your computer

[firmware-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading Firmware...
SubTitle=Do not turn off your computer

[system-reset]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Resetting System...
SubTitle=Do not turn off your computer
""")

    (DEST / "LICENSE.md").write_text("""# Xen Plymouth theme

Copyright 2026 atalhatabak.

Distributed under the GNU General Public License v3.0 or later (GPL-3.0-or-later).
Regenerate with `python3 scripts/render-plymouth.py` from the repository root.
""")
    print(f"Generated Xen Plymouth theme in {DEST.relative_to(ROOT)} ({FRAMES} spinner frames + preview).")


if __name__ == "__main__":
    main()
