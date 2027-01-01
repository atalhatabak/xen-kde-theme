// SPDX-FileCopyrightText: 2026 atalhatabak
// SPDX-License-Identifier: GPL-3.0-or-later
//
// KWin keeps tiles separately for each virtual desktop. A tiled window that is on all
// desktops is tiled only where you tiled it, and jumps back to its old size on the others.
// Remember where the window was before the switch, and put it back there afterwards.
const windows = new Map(); // window -> { geometry, tiled, tiles: { desktop id: geometry } }
const desktops = {};       // screen name -> id of the desktop we last handled

const desktopOf = (screen) => String(workspace.currentDesktopForScreen(screen).id);
const copy = (g) => ({ x: g.x, y: g.y, width: g.width, height: g.height });
const same = (a, b) => !!a && !!b && ["x", "y", "width", "height"].every((k) => Math.abs(a[k] - b[k]) < 1);

function updateDesktops() {
    workspace.screens.forEach((s) => { desktops[s.name] = desktopOf(s); });
}

// KWin moves the windows before it tells us about the switch. Ignore those changes.
function switching() {
    return workspace.screens.some((s) => s.name in desktops && desktops[s.name] !== desktopOf(s));
}

function remember(w, state) {
    if (switching() || w.fullScreen || w.maximizeMode !== 0) return;
    state.geometry = copy(w.frameGeometry);
    state.tiled = w.tile !== null;
    if (state.tiled) state.tiles[desktopOf(w.output)] = state.geometry;
}

function track(w) {
    if (!w.normalWindow) return;
    const state = { geometry: null, tiled: false, tiles: {} };
    windows.set(w, state);
    w.frameGeometryChanged.connect(() => remember(w, state));
    w.tileChanged.connect(() => remember(w, state));
    remember(w, state);
}

function putBack(w, state) {
    if (!w.onAllDesktops || !state.geometry || w.fullScreen || w.maximizeMode !== 0 || w.move || w.resize) return;
    const tile = w.tile;
    if (tile) {
        // Tiled here too. Keep the tile if it is the same place, otherwise the last place wins.
        if (same(state.tiles[desktopOf(w.output)], state.geometry)) return;
        tile.unmanage(w);
    } else if (!state.tiled) {
        return;
    }
    w.frameGeometry = state.geometry;
}

updateDesktops();
workspace.windowList().forEach(track);
workspace.windowAdded.connect(track);
workspace.windowRemoved.connect((w) => windows.delete(w));
workspace.screensChanged.connect(updateDesktops);
workspace.currentDesktopChanged.connect(() => {
    windows.forEach((state, w) => putBack(w, state));
    updateDesktops();
    windows.forEach((state, w) => { state.tiled = w.tile !== null; });
});
