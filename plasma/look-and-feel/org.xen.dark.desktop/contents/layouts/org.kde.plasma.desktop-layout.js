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

// Return the launcher of the first installed application, or the fallback.
function launcher(names, fallback) {
    for (var n = 0; n < names.length; n++) {
        if (applicationExists(names[n])) {
            return ["applications:" + names[n]];
        }
    }
    return fallback ? [fallback] : [];
}

const launchers = [].concat(
    launcher(["brave-origin.desktop"], "preferred://browser"),
    launcher(["org.kde.dolphin.desktop"], "preferred://filemanager"),
    launcher(["com.microsoft.VSCode.desktop", "code.desktop", "visual-studio-code.desktop", "code-oss.desktop", "codium.desktop"]),
    launcher(["obsidian.desktop", "md.obsidian.Obsidian.desktop"])
);

// Background tools that stay in the popup of the system tray, even while they ask for attention.
// Command -> the name the tool gives its tray icon.
const backgroundTools = { "syncthingtray": "Syncthing Tray", "cachy-update": "Cachy-Update" };
const hiddenTrayItems = Object.keys(backgroundTools).filter(function (command) {
    return applicationExists(command);
}).map(function (command) {
    return backgroundTools[command];
});

function hideTrayItems(widget, items) {
    // Older Plasma 6 versions keep the settings of the system tray in a containment of its own.
    var containment = widget.readConfig("SystrayContainmentId");
    var tray = containment ? desktopById(containment) : widget;
    if (tray && items.length > 0) {
        tray.currentConfigGroup = ["General"];
        tray.writeConfig("hiddenItems", items);
        tray.reloadConfig();
    }
}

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
    tasks.writeConfig("launchers", launchers);

    // Right section: network speed, system tray, clock, peek at desktop.
    // Netspeed is a required dependency, like Modern Clock below.
    panel.addWidget("org.kde.netspeedWidget");
    panel.addWidget("org.kde.plasma.marginsseparator");
    hideTrayItems(panel.addWidget("org.kde.plasma.systemtray"), hiddenTrayItems);
    panel.addWidget("org.kde.plasma.digitalclock");
    panel.addWidget("org.kde.plasma.showdesktop");
}

// Mirror wallpaper plugin & desktop widgets across all screens and all activities
// desktops() returns only the desktops that already exist: those of the current activity.
var allDesktops = [];
activities().forEach(function (activity) {
    allDesktops = allDesktops.concat(desktopsForActivity(activity));
});
if (allDesktops.length === 0) {
    allDesktops = desktops();
}

// Round down to the 16 px grid of the desktop
function cells(length) {
    return Math.floor(length / 16) * 16;
}

// Add the widgets without a position and write the positions at the end instead. Given a size,
// addWidget() draws a widget before it is ready, which leaves the system monitor empty until
// Plasma restarts. It also does not save the position on a desktop that is not visible, such as
// one of another activity.
for (var i = 0; i < allDesktops.length; i++) {
    var desktop = allDesktops[i];
    desktop.wallpaperPlugin = "org.kde.image";
    desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktop.writeConfig("Color", "#15191f");

    var geo = screenGeometry(desktop.screen);
    if (!geo || geo.width <= 0) {
        geo = screenGeometry(0);
    }

    var sysmon = desktop.addWidget("org.kde.plasma.systemmonitor.cpu");
    sysmon.currentConfigGroup = ["Appearance"];
    sysmon.writeConfig("showTitle", false);
    sysmon.writeConfig("chartFace", "org.kde.ksysguard.piechart");
    sysmon.currentConfigGroup = ["Sensors"];
    sysmon.writeConfig("totalSensors", '["os/system/uptime"]');
    sysmon.writeConfig("highPrioritySensorIds", '["cpu/all/usage","memory/physical/usedPercent"]');
    sysmon.writeConfig("lowPrioritySensorIds", '["gpu/all/usage","gpu/all/usedPercent","disk/all/read","disk/all/write","network/all/download","network/all/upload","cpu/all/averageTemperature","gpu/gpu0/temperature"]');
    sysmon.currentConfigGroup = ["SensorLabels"];
    sysmon.writeConfig("cpu/all/usage", "CPU Usage");
    sysmon.writeConfig("memory/physical/usedPercent", "Memory Usage");
    sysmon.writeConfig("gpu/all/usage", "GPU Usage");
    sysmon.writeConfig("gpu/all/usedPercent", "VRAM Usage");
    sysmon.writeConfig("disk/all/read", "Read");
    sysmon.writeConfig("disk/all/write", "Write");
    sysmon.writeConfig("network/all/download", "Download");
    sysmon.writeConfig("network/all/upload", "Upload");
    sysmon.writeConfig("cpu/all/averageTemperature", "CPU Temp");
    sysmon.writeConfig("gpu/gpu0/temperature", "GPU Temp");
    sysmon.reloadConfig();

    // Modern Clock is a required dependency: install.sh bundles it and the KDE Store pulls it.
    // It stays white, its default, because its colors cannot follow a light/dark switch.
    var clockW = 640;
    // Centered, but right of the system monitor on a narrow screen: Plasma separates widgets that
    // overlap, which can push the monitor off the screen.
    var clockX = Math.max(416, Math.round((geo.width - clockW) / 32) * 16);
    var modernClock = desktop.addWidget("com.github.prayag2.modernclock");
    modernClock.currentConfigGroup = ["Appearance"];
    modernClock.writeConfig("use_24_hour_format", true);

    var positions = "Applet-" + sysmon.id + ":16,16,400,272,0;"
        + "Applet-" + modernClock.id + ":" + clockX + ",0," + clockW + ",176,0;";

    // A sticky note in each bottom corner of the primary screen, below the system monitor and above
    // the panel. The widget is part of kdeplasma-addons, which is not installed on every computer.
    if (desktop.screen === 0 && knownWidgetTypes.indexOf("org.kde.plasma.notes") >= 0) {
        var noteW = Math.min(448, cells((geo.width - 48) / 2));
        var noteH = Math.min(448, cells(geo.height - 64 - 352));
        [16, cells(geo.width - 16 - noteW)].forEach(function (noteX, right) {
            // A note shows the file in ~/.local/share/plasma_notes named by its noteId. The name has to
            // be new every time: when a layout is applied again, Plasma trashes the files of the old
            // notes, and a new note with the same name would be empty after the next login.
            var noteId = "xen-" + (right ? "right" : "left") + "-" + i + "-" + Date.now();
            // A layout script can only write "key=value" files. The HTML comment hides the key.
            ConfigFile(userDataPath("data", "plasma_notes/" + noteId))
                .writeEntry("<!--", "--><b>XEN THEME</b><br>Click to edit this note.");
            var note = desktop.addWidget("org.kde.plasma.notes");
            note.currentConfigGroup = ["General"];
            note.writeConfig("noteId", noteId);
            note.writeConfig("color", "translucent-light"); // Light text, for the dark foot of the wallpapers
            positions += "Applet-" + note.id + ":" + noteX + "," + cells(geo.height - 64 - noteH) + ","
                + noteW + "," + noteH + ",0;";
        });
    }

    desktop.currentConfigGroup = [];
    desktop.writeConfig("ItemGeometries-" + geo.width + "x" + geo.height, positions);
    desktop.writeConfig("ItemGeometriesHorizontal", positions);
}
