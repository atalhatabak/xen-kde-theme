/*
    SPDX-FileCopyrightText: 2026 atalhatabak
    SPDX-License-Identifier: GPL-3.0-or-later

    Xen Dark Plasma 6 optional desktop & panel layout.
    Applied only when the user explicitly selects "Desktop and window layout".
    Uses native Plasma 6 scripting to mirror the layout across all screens and activities.
*/

// Configure 2x2 virtual desktop grid for the panel pager
var kwinDesktops = ConfigFile("kwinrc", "Desktops");
kwinDesktops.writeEntry("Number", 4);
kwinDesktops.writeEntry("Rows", 2);

var shellConfig = ConfigFile("plasmashellrc");
shellConfig.group = "PlasmaViews";
const maximumAspectRatio = 21 / 9;

// Create an identical 33px always-translucent floating bottom panel on every connected screen
for (var s = 0; s < screenCount; s++) {
    var panel = new Panel;
    panel.screen = s;
    panel.location = "bottom";
    panel.floating = true;
    panel.hiding = "none";
    panel.height = 33;

    if ("opacity" in panel) {
        panel.opacity = "translucent";
    }
    var panelView = ConfigFile(shellConfig, "Panel " + panel.id);
    panelView.writeEntry("panelOpacity", 2);

    if (panel.formFactor === "horizontal") {
        var panelGeo = screenGeometry(s);
        if (panelGeo && panelGeo.height > 0) {
            var maximumWidth = Math.ceil(panelGeo.height * maximumAspectRatio);
            if (panelGeo.width > maximumWidth) {
                panel.alignment = "center";
                panel.minimumLength = maximumWidth;
                panel.maximumLength = maximumWidth;
            }
        }
    }

    // Left section: launcher, 2x2 virtual desktop pager, icons-only task manager
    var kickoff = panel.addWidget("org.kde.plasma.kickoff");
    kickoff.currentConfigGroup = ["General"];
    kickoff.writeConfig("icon", "start-here-xen");

    var pager = panel.addWidget("org.kde.plasma.pager");
    pager.currentConfigGroup = ["General"];
    pager.writeConfig("displayedText", "None");

    var tasks = panel.addWidget("org.kde.plasma.icontasks");
    tasks.currentConfigGroup = ["General"];
    tasks.writeConfig("wheelEnabled", "AllTask");
    tasks.writeConfig("showOnlyCurrentScreen", true);
    tasks.writeConfig("launchers", [
        "applications:brave-origin.desktop",
        "applications:org.kde.dolphin.desktop",
        "applications:com.microsoft.VSCode.desktop",
        "applications:obsidian.desktop"
    ]);

    panel.addWidget("org.kde.plasma.marginsseparator");

    // Right section: system tray, clock, peek at desktop
    panel.addWidget("org.kde.plasma.systemtray");
    panel.addWidget("org.kde.plasma.digitalclock");
    panel.addWidget("org.kde.plasma.showdesktop");
}

// Mirror wallpaper plugin & desktop widgets across all screens and all activities
var allDesktops = desktops();
var hasModernClock = knownWidgetTypes.indexOf("com.github.prayag2.modernclock") !== -1;

for (var i = 0; i < allDesktops.length; i++) {
    var desktop = allDesktops[i];
    desktop.wallpaperPlugin = "org.kde.image";
    desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktop.writeConfig("Color", "#15191f");

    var geo = screenGeometry(desktop.screen);
    if (!geo || geo.width <= 0) {
        geo = screenGeometry(0);
    }

    var sysmon = desktop.addWidget("org.kde.plasma.systemmonitor.cpu", 1, 1, 400, 270);
    sysmon.currentConfigGroup = ["Appearance"];
    sysmon.writeConfig("showTitle", false);
    sysmon.writeConfig("chartFace", "org.kde.ksysguard.piechart");
    sysmon.currentConfigGroup = ["Sensors"];
    sysmon.writeConfig("totalSensors", '["os/system/uptime"]');
    sysmon.writeConfig("highPrioritySensorIds", '["cpu/all/usage","memory/physical/usedPercent"]');
    sysmon.writeConfig("lowPrioritySensorIds", '["gpu/all/usage","gpu/all/usedPercent","disk/all/read","disk/all/write","network/all/download","network/all/upload"]');
    sysmon.currentConfigGroup = ["SensorLabels"];
    sysmon.writeConfig("cpu/all/usage", "CPU Usage");
    sysmon.writeConfig("memory/physical/usedPercent", "Memory Usage");
    sysmon.writeConfig("gpu/all/usage", "GPU Usage");
    sysmon.writeConfig("gpu/all/usedPercent", "VRAM Usage");
    sysmon.writeConfig("disk/all/read", "Read");
    sysmon.writeConfig("disk/all/write", "Write");
    sysmon.writeConfig("network/all/download", "Download");
    sysmon.writeConfig("network/all/upload", "Upload");
    sysmon.reloadConfig();

    if (hasModernClock) {
        var clockW = 600;
        var clockH = 180;
        var clockX = Math.round((geo.width - clockW) / 2);
        var modernClock = desktop.addWidget("com.github.prayag2.modernclock", clockX, 0, clockW, clockH);
        modernClock.currentConfigGroup = ["Appearance"];
        modernClock.writeConfig("use_24_hour_format", true);
        modernClock.writeConfig("day_font_color", "#e7ebf0");
        modernClock.writeConfig("date_font_color", "#e7ebf0");
        modernClock.writeConfig("time_font_color", "#e7ebf0");
    } else {
        var fallbackW = 320;
        var fallbackH = 120;
        var fallbackClock = desktop.addWidget(
            "org.kde.plasma.digitalclock",
            Math.round((geo.width - fallbackW) / 2),
            0,
            fallbackW,
            fallbackH
        );
        fallbackClock.currentConfigGroup = ["Appearance"];
        fallbackClock.writeConfig("showDate", true);
        fallbackClock.writeConfig("showSeconds", false);
        fallbackClock.writeConfig("autoFontAndSize", true);
    }
}
