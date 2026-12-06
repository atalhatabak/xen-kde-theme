/*
    SPDX-FileCopyrightText: 2026 atalhatabak
    SPDX-License-Identifier: GPL-3.0-or-later
*/

import QtQuick
import QtQuick.Effects
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: "#15191f"

    property int stage

    onStageChanged: {
        if (stage == 2) {
            introAnimation.running = true;
        } else if (stage == 5) {
            outroAnimation.running = true;
        }
    }

    Image {
        id: backdropSource
        anchors.fill: parent
        source: "images/backdrop.jpg"
        fillMode: Image.PreserveAspectCrop
        smooth: true
        visible: false
    }

    MultiEffect {
        anchors.fill: backdropSource
        source: backdropSource
        blurEnabled: true
        blurMax: 64
        blur: 0.75
    }

    Rectangle {
        anchors.fill: parent
        color: "#15191f"
        opacity: 0.34
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Rectangle {
            id: glassCard
            width: Math.min(parent.width * 0.78, Kirigami.Units.gridUnit * 22)
            height: Kirigami.Units.gridUnit * 12
            anchors.centerIn: parent
            radius: 24
            color: Qt.rgba(0.082, 0.098, 0.122, 0.72)
            border.width: 1
            border.color: Qt.rgba(0.580, 0.651, 0.722, 0.22)

            Column {
                anchors.centerIn: parent
                spacing: Kirigami.Units.gridUnit * 1.6

                Image {
                    id: wordmark
                    anchors.horizontalCenter: parent.horizontalCenter
                    asynchronous: true
                    source: "images/xen-wordmark.svg"
                    sourceSize.width: Kirigami.Units.gridUnit * 11
                    sourceSize.height: Kirigami.Units.gridUnit * 3.3
                }

                Image {
                    id: busyIndicator
                    anchors.horizontalCenter: parent.horizontalCenter
                    asynchronous: true
                    source: "images/spinner.svg"
                    sourceSize.width: Kirigami.Units.gridUnit * 1.9
                    sourceSize.height: Kirigami.Units.gridUnit * 1.9

                    RotationAnimator on rotation {
                        from: 0
                        to: 360
                        duration: 1400
                        loops: Animation.Infinite
                        running: Kirigami.Units.longDuration > 1
                    }
                }
            }
        }
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: content
        from: 0
        to: 1
        duration: Kirigami.Units.veryLongDuration * 2
        easing.type: Easing.InOutQuad
    }

    OpacityAnimator {
        id: outroAnimation
        running: false
        target: busyIndicator
        from: 1
        to: 0
        duration: Kirigami.Units.longDuration
        easing.type: Easing.InOutQuad
    }
}
