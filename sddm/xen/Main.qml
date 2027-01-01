/*
    SPDX-FileCopyrightText: 2026 atalhatabak
    SPDX-License-Identifier: GPL-3.0-or-later
*/

// KDE's own Breeze login screen with the Xen wallpaper. Only Breeze handles passwords, and its
// updates apply here too.
import QtQuick
import "../breeze" as Breeze

Breeze.Main {
    // Breeze would look for a relative path, such as an image chosen in System Settings, in its own folder.
    Component.onCompleted: config.background = Qt.resolvedUrl(config.background).toString()
}
