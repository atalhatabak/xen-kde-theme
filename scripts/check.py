#!/usr/bin/env python3
"""Check package references, licenses, SVGs and offline asset integrity."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import configparser
import gzip
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def read_ini(path):
    result = configparser.ConfigParser(interpolation=None, strict=False)
    result.optionxform = str
    result.read(path)
    return result


AUTHOR = "atalhatabak"


def authors(metadata):
    return [author["Name"] for author in metadata["KPlugin"]["Authors"]]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check():
    for name in ["GPL-3.0.txt", "Utterly-GPL-2.0.md", "Breeze-Icons-LGPL-3.0.txt", "CC-BY-SA-4.0.txt"]:
        require((ROOT / "licenses" / name).is_file(), f"Missing license: {name}")
    for dark in (False, True):
        name = "XenDark" if dark else "Xen"
        title = "Xen Dark" if dark else "Xen"
        global_id = "org.xen.dark.desktop" if dark else "org.xen.desktop"
        package = ROOT / "plasma/look-and-feel" / global_id
        metadata = json.loads((package / "metadata.json").read_text())
        require(metadata["KPlugin"]["Name"] == title, "Incorrect global theme name")
        require(metadata["KPlugin"]["Id"] == global_id, "Incorrect global theme ID")
        require(metadata["KPackageStructure"] == "Plasma/LookAndFeel", "Wrong package structure")
        require(authors(metadata) == [AUTHOR], "The Global Theme author must be " + AUTHOR)
        defaults = read_ini(package / "contents/defaults")
        allowed = {"kdeglobals][General", "kdeglobals][KDE", "kdeglobals][Icons",
                   "plasmarc][Theme", "Wallpaper", "kwinrc][org.kde.kdecoration2", "ksplashrc][KSplash"}
        require(set(defaults.sections()) == allowed, "Global defaults contain unexpected settings")
        require(defaults["kdeglobals][General"]["ColorScheme"] == name, "Broken color reference")
        require(defaults["kdeglobals][Icons"]["Theme"] == name, "Broken icon reference")
        require(defaults["plasmarc][Theme"]["name"] == name, "Broken Plasma style reference")
        require(defaults["Wallpaper"]["Image"] == "North", "Broken default wallpaper reference")
        require(defaults["kwinrc][org.kde.kdecoration2"]["theme"] == "__aurorae__svg__" + name, "Broken decoration reference")
        require(defaults["kwinrc][org.kde.kdecoration2"]["BorderSize"] == "None", "Window borders must be disabled")
        require(defaults["kdeglobals][KDE"]["widgetStyle"] == ("kvantum-dark" if dark else "kvantum"), "Unpaired Kvantum style")
        require(defaults["ksplashrc][KSplash"]["Theme"] == global_id, "Broken splash screen reference")
        require((package / "contents/splash/Splash.qml").is_file(), f"Missing splash QML: {global_id}")
        require((package / "contents/splash/images/xen-wordmark.svg").is_file(), f"Missing splash wordmark: {global_id}")
        require((package / "contents/splash/images/spinner.svg").is_file(), f"Missing splash spinner: {global_id}")
        require((package / "contents/splash/images/backdrop.jpg").is_file(), f"Missing splash backdrop: {global_id}")
        require((package / "contents/layouts/org.kde.plasma.desktop-layout.js").is_file(), f"Missing desktop layout: {global_id}")
        require(not any(p.name in {"plasmoids", "plasmoidsetupscripts"} for p in package.rglob("*")), "Unexpected bundled plasmoids")

        colors = read_ini(ROOT / "color-schemes" / (name + ".colors"))
        require(colors["General"]["Name"] == title, "Incorrect color scheme name")
        kv = read_ini(ROOT / "components/kvantum/Xen" / (name + ".kvconfig"))
        for key in ("composite", "translucent_windows", "blurring", "popup_blurring"):
            require(kv["%General"][key] == "true", f"Blur disabled: {name}/{key}")
        require(kv["Hacks"]["blur_translucent"] == "true", "Kvantum translucency blur is disabled")
        # Kvantum applies layout_margin to every layout. Dolphin's status bar gives its free-space
        # bar and label a fixed 30 px row with style-default vertical margins, so values above
        # Breeze's 6 px clip the "X GiB free" text.
        require(int(kv["%General"]["layout_margin"]) <= 6, f"layout_margin above 6 clips Dolphin's free-space label: {name}")

        rc = read_ini(ROOT / "aurorae" / name / (name + "rc"))
        require(all(rc["Layout"]["Border" + edge] == "0" for edge in ("Left", "Right", "Bottom")),
                "Aurorae window borders must be disabled")
        require(not {"LeftButtons", "RightButtons"} & set(rc["General"]), "Decoration imposes button positions")
        desktop = read_ini(ROOT / "aurorae" / name / "metadata.desktop")
        require(desktop.has_section("Desktop Entry") and desktop["Desktop Entry"]["Name"] == title,
                "Missing Aurorae SVG theme-provider metadata")
        aurorae_meta = json.loads((ROOT / "aurorae" / name / "metadata.json").read_text())
        require(aurorae_meta["KPlugin"]["Id"] == name and aurorae_meta["KPackageStructure"] == "KWin/Aurorae",
                f"Invalid aurorae metadata: {name}")
        require(aurorae_meta["KPlugin"]["License"] == "GPL-3.0-or-later", f"Unexpected aurorae license: {name}")
        require(authors(aurorae_meta) == [AUTHOR], f"Unexpected aurorae authors: {name}")
        require((ROOT / "aurorae" / name / "LICENSE.md").is_file(), f"Missing notice: aurorae/{name}/LICENSE.md")
        require((ROOT / "aurorae" / name / "COPYING").is_file(), f"Missing COPYING: aurorae/{name}/COPYING")

        style_meta = json.loads((ROOT / "plasma/desktoptheme" / name / "metadata.json").read_text())
        require(style_meta["KPlugin"]["Id"] == name and style_meta["KPackageStructure"] == "Plasma/Theme",
                f"Invalid plasma/desktoptheme metadata: {name}")
        require(authors(style_meta)[0] == AUTHOR and "Himprakash Deka" in authors(style_meta),
                f"Missing author or upstream credit: plasma/desktoptheme/{name}")
        require((ROOT / "plasma/desktoptheme" / name / "LICENSE.md").is_file(),
                f"Missing notice: plasma/desktoptheme/{name}/LICENSE.md")

        for header in ["Colors:Header", "Colors:Header][Inactive"]:
            require(colors[header]["BackgroundNormal"] == colors["Colors:Window"]["BackgroundNormal"],
                    "Header and window background differ")
        for key in ["activeBackground", "inactiveBackground", "activeBlend", "inactiveBlend"]:
            require(colors["WM"][key] == colors["Colors:Window"]["BackgroundNormal"], "Window-manager titlebar color differs")
        palette = json.loads((ROOT / "palettes.json").read_text())[name]
        require(kv["GeneralColors"]["window.color"] == palette["window"], "Kvantum does not match the palette")
        require(abs(1 - int(kv["%General"]["reduce_window_opacity"]) / 100 - palette["opacity"]) < 0.001,
                "Window opacity does not match the palette")
        for group in ["MenuBar", "Toolbar"]:
            require(kv[group]["frame"] == "false" and kv[group]["interior"] == "false", "A header draws an extra surface layer")
        for preview_file in ("preview.png", "fullscreenpreview.jpg", "splash.png"):
            require((package / "contents/previews" / preview_file).is_file(),
                    f"Missing global theme preview: {global_id}/{preview_file}")
        for category in ["View", "Window", "Button", "Selection"]:
            group = colors["Colors:" + category]
            contrast = contrast_ratio(group["ForegroundNormal"], group["BackgroundNormal"])
            require(contrast >= 4.5, f"Insufficient text contrast: {name}/{category}: {contrast:.2f}")

    for notice in ["AUTHORS", "LICENSE.md", "COPYING"]:
        require((ROOT / "components/kvantum/Xen" / notice).is_file(), f"Missing Kvantum notice: {notice}")

    for wallpaper in ["Bamboo", "North"]:
        wdir = ROOT / "wallpapers" / wallpaper
        wmeta = json.loads((wdir / "metadata.json").read_text())
        require(wmeta["KPlugin"]["License"] == "CC-BY-SA-4.0", f"Wallpaper license must be CC-BY-SA-4.0: {wallpaper}")
        require((wdir / "LICENSE.md").is_file() and (wdir / "LICENSE").is_file(), f"Missing wallpaper license files: {wallpaper}")

    plymouth = ROOT / "plymouth/xen"
    ply_cfg = read_ini(plymouth / "xen.plymouth")
    require(ply_cfg["Plymouth Theme"]["Name"] == "Xen", "Incorrect Plymouth theme name")
    require(ply_cfg["Plymouth Theme"]["ModuleName"] == "two-step", "Unexpected Plymouth module")
    require((plymouth / "watermark.png").is_file() and (plymouth / "preview.png").is_file() and (plymouth / "LICENSE.md").is_file(),
            "Incomplete Plymouth theme")
    require(len(list(plymouth.glob("throbber-*.png"))) >= 12, "Missing Plymouth spinner frames")

    for name in ["Xen", "XenDark"]:
        yakuake = ROOT / "yakuake" / name
        for req_file in ["tabs.skin", "title.skin", "icon.svg", "LICENSE.md"]:
            require((yakuake / req_file).is_file(), f"Missing Yakuake file: {name}/{req_file}")
        kate = json.loads((ROOT / "kate" / (name + ".theme")).read_text())
        palette = json.loads((ROOT / "palettes.json").read_text())[name]
        require(kate["metadata"]["name"] == palette["name"], f"Incorrect Kate theme name: {name}")
        require(kate["editor-colors"]["BackgroundColor"] == palette["window"], f"Kate background differs: {name}")
        fg = ",".join(str(int(kate["text-styles"]["Normal"]["text-color"][i:i + 2], 16)) for i in (1, 3, 5))
        bg = ",".join(str(int(palette["window"][i:i + 2], 16)) for i in (1, 3, 5))
        require(contrast_ratio(fg, bg) >= 4.5, f"Insufficient Kate text contrast: {name}")

    obs_manifest = json.loads((ROOT / "extras/obsidian/Xen/manifest.json").read_text())
    require(obs_manifest["name"] == "Xen" and obs_manifest["author"] == AUTHOR, "Invalid Obsidian manifest")
    require((ROOT / "extras/obsidian/Xen/theme.css").is_file(), "Missing Obsidian theme.css")
    require((ROOT / "extras/obsidian/Xen/LICENSE").is_file(), "Missing Obsidian LICENSE")
    vscode_pkg = json.loads((ROOT / "extras/vscode/xen-theme/package.json").read_text())
    require(vscode_pkg["name"] == "xen-theme" and len(vscode_pkg["contributes"]["themes"]) == 2, "Invalid VS Code package.json")
    require((ROOT / "extras/vscode/xen-theme/LICENSE.txt").is_file(), "Missing VS Code LICENSE.txt")
    require((ROOT / "extras/vscode/xen-theme-1.0.0.vsix").is_file(), "Missing VS Code VSIX package")
    for theme in vscode_pkg["contributes"]["themes"]:
        json.loads((ROOT / "extras/vscode/xen-theme" / theme["path"]).read_text())
    require((ROOT / "extras/README.md").is_file(), "Missing extras/README.md")

    count = 0
    for directory in ["plasma", "aurorae", "components", "yakuake"]:
        for path in (ROOT / directory).rglob("*"):
            if path.suffix not in {".svg", ".svgz"}:
                continue
            if path.is_symlink():
                continue
            try:
                data = path.read_bytes()
                ET.fromstring(gzip.decompress(data) if path.suffix == ".svgz" else data)
            except ET.ParseError as error:
                raise ValueError(f"Invalid SVG {path.relative_to(ROOT)}: {error}") from error
            count += 1
    for path in ROOT.rglob("*"):
        if any(part in {".git", "build", "dist"} for part in path.relative_to(ROOT).parts):
            continue
        if path.is_symlink():
            require(path.exists(), f"Broken link: {path.relative_to(ROOT)}")
            require(path.resolve().is_relative_to(ROOT), f"External link: {path.relative_to(ROOT)}")
    with tempfile.TemporaryDirectory(prefix="xen-icons-check-") as tmp:
        target = Path(tmp)
        with tarfile.open(ROOT / "icons/Xen-Icons.tar.xz") as archive:
            archive.extractall(target, filter="data")
        for path in target.rglob("*"):
            if path.is_symlink():
                require(path.exists(), f"Broken icon link: {path.relative_to(target)}")
            elif path.suffix == ".svg":
                ET.parse(path)
                count += 1
        for name in ["Xen", "XenDark"]:
            theme = read_ini(target / name / "index.theme")
            require(theme["Icon Theme"]["Name"] == ("Xen" if name == "Xen" else "Xen Dark"), "Incorrect icon name")
            for directory in theme["Icon Theme"]["Directories"].split(","):
                require((target / name / directory).is_dir(), f"Missing icon directory: {directory}")
            for size in (16, 22, 32, 48, 64, 96):
                require((target / name / f"places/{size}/start-here-xen.svg").is_file(),
                        f"Missing launcher icon: {name}/places/{size}/start-here-xen.svg")
    source = json.loads((ROOT / "sources.json").read_text())
    for path, expected in source["archives"].items():
        require(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"Archive checksum changed: {path}")
    print(f"Validated both Xen variants, Splash Screen, Plymouth, Kate, Yakuake, Extras, {count} SVG sources, internal links, contrast and licenses.")


def contrast_ratio(foreground, background):
    def luminance(rgb):
        values = [int(v) / 255 for v in rgb.split(",")]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
        return sum(v * w for v, w in zip(linear, [0.2126, 0.7152, 0.0722]))
    values = sorted([luminance(foreground), luminance(background)])
    return (values[1] + 0.05) / (values[0] + 0.05)


if __name__ == "__main__":
    check()
