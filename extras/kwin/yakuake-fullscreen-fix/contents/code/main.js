// SPDX-FileCopyrightText: 2026 atalhatabak
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Yakuake uses "maximized" as its full screen mode. If it is hidden and shown again
// while full screen, KWin forgets the normal size, so leaving full screen keeps the
// window full height with an empty area below the terminal. Remember the last normal
// size, as a share of the screen, and put it back.
let normal = null;

function track(w) {
    if (String(w.resourceClass) !== "org.kde.yakuake" || !w.normalWindow) return;
    const area = () => workspace.clientArea(KWin.MaximizeArea, w);
    const isFull = () => w.frameGeometry.height >= area().height;
    let wasMaximized = w.maximizeMode !== 0;

    const remember = () => {
        if (w.maximizeMode !== 0 || wasMaximized || isFull()) return;
        const a = area(), g = w.frameGeometry;
        normal = { x: (g.x - a.x) / a.width, w: g.width / a.width, h: g.height / a.height };
    };
    w.frameGeometryChanged.connect(remember);
    w.maximizedChanged.connect(() => {
        if (w.maximizeMode !== 0) { wasMaximized = true; return; }
        if (normal && isFull()) {
            const a = area();
            w.frameGeometry = { x: Math.round(a.x + normal.x * a.width), y: a.y,
                                width: Math.round(normal.w * a.width), height: Math.round(normal.h * a.height) };
        }
        wasMaximized = false;
    });
    remember();
}

workspace.windowList().forEach(track);
workspace.windowAdded.connect(track);
