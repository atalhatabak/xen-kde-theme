/*
    SPDX-FileCopyrightText: 2026 atalhatabak
    SPDX-License-Identifier: GPL-3.0-or-later
*/

import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami

Rectangle {
    id: root

    // Set by KSplash. The animation does not depend on it, because the number and timing of
    // the stages differ between Plasma releases.
    property int stage

    readonly property bool animated: Kirigami.Units.longDuration > 1
    readonly property color light: "#dcebf8"

    // 0 to 1: drawing the symbol, once.
    property real intro: animated ? 0 : 1
    // 0 to 1: light passing over the symbol and along the line, repeated.
    property real cycle: 0

    function ease(value) {
        const t = Math.min(Math.max(value, 0), 1);
        return t * t * (3 - 2 * t);
    }

    function translucent(tint, alpha) {
        return Qt.rgba(tint.r, tint.g, tint.b, alpha);
    }

    color: "#11151b"

    SequentialAnimation {
        running: root.animated
        NumberAnimation { target: root; property: "intro"; from: 0; to: 1; duration: 900 }
        NumberAnimation { target: root; property: "cycle"; from: 0; to: 1; duration: 2000; loops: Animation.Infinite }
    }

    // The wallpaper out of focus, so the desktop appears by coming into focus.
    Image {
        id: backdrop
        anchors.fill: parent
        source: "images/backdrop.jpg"
        fillMode: Image.PreserveAspectCrop

        OpacityAnimator on opacity {
            running: root.animated
            from: 0
            to: 1
            duration: 700
            easing.type: Easing.OutQuad
        }
        ScaleAnimator on scale {
            running: root.animated
            from: 1.07
            to: 1
            duration: 6000
            easing.type: Easing.OutCubic
        }
    }

    // One blade of the symbol, in the same 120x112 box as scripts/render-plymouth.py.
    component Blade: Shape {
        id: blade

        property string outline
        property alias fill: body.fillGradient
        property real direction: 1
        property real sheen: 0
        property real strength: 1
        readonly property real position: -100 + 200 * root.ease(sheen)

        width: 120
        height: 112
        preferredRendererType: Shape.CurveRenderer

        ShapePath {
            id: body
            strokeWidth: -1
            PathSvg { path: blade.outline }
        }
        ShapePath {
            strokeWidth: -1
            fillGradient: LinearGradient {
                x1: 60 + (blade.position - 40) * 44 / 56
                y1: 56 + (blade.position - 40) * blade.direction
                x2: 60 + (blade.position + 40) * 44 / 56
                y2: 56 + (blade.position + 40) * blade.direction
                GradientStop { position: 0; color: root.translucent(root.light, 0) }
                GradientStop { position: 0.5; color: root.translucent(root.light, blade.strength) }
                GradientStop { position: 1; color: root.translucent(root.light, 0) }
            }
            PathSvg { path: blade.outline }
        }
    }

    Item {
        id: symbol
        anchors.centerIn: parent
        width: 120
        height: 112
        scale: Kirigami.Units.gridUnit / 18

        // Drawn from the bottom up.
        Item {
            readonly property real shown: root.ease((root.intro - 0.25) / 0.75)
            anchors.bottom: parent.bottom
            width: parent.width
            height: parent.height * shown
            clip: shown < 1
            opacity: Math.min(shown * 4, 1)

            Blade {
                anchors.bottom: parent.bottom
                outline: "M85.53 3.15Q88 0 92.00 0.00L116.00 0.00Q120 0 117.53 3.15L34.47 108.85Q32 112 28.00 112.00L4.00 112.00Q0 112 2.47 108.85Z"
                direction: -1
                sheen: (root.cycle - 0.14) / 0.52
                strength: 0.6
                fill: LinearGradient {
                    x1: 104; y1: 0; x2: 16; y2: 112
                    GradientStop { position: 0; color: "#94a6b8" }
                    GradientStop { position: 0.42; color: "#3a4653" }
                    GradientStop { position: 0.58; color: "#3a4653" }
                    GradientStop { position: 1; color: "#7d90a3" }
                }
            }
        }

        // Drawn from the top down.
        Item {
            readonly property real shown: root.ease(root.intro / 0.75)
            width: parent.width
            height: parent.height * shown
            clip: shown < 1
            opacity: Math.min(shown * 4, 1)

            Blade {
                outline: "M2.47 3.15Q0 0 4.00 0.00L28.00 0.00Q32 0 34.47 3.15L117.53 108.85Q120 112 116.00 112.00L92.00 112.00Q88 112 85.53 108.85Z"
                sheen: root.cycle / 0.52
                strength: 0.95
                fill: LinearGradient {
                    x1: 16; y1: 0; x2: 104; y2: 112
                    GradientStop { position: 0; color: "#eef2f6" }
                    GradientStop { position: 1; color: "#a3b3c3" }
                }
            }
        }

        // The line below the symbol, lit from the center outwards.
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 155
            width: 160
            height: 2
            radius: 1
            color: "#2994a6b8"
            opacity: root.ease((root.intro - 0.6) / 0.4)

            Rectangle {
                anchors.centerIn: parent
                width: parent.width * root.ease((root.cycle - 0.36) / 0.5)
                height: parent.height
                radius: 1
                opacity: Math.pow(Math.sin(Math.PI * Math.max((root.cycle - 0.36) / 0.64, 0)), 2)
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: root.translucent("#eef4f9", 0) }
                    GradientStop { position: 0.5; color: "#eef4f9" }
                    GradientStop { position: 1; color: root.translucent("#eef4f9", 0) }
                }
            }
        }
    }
}
