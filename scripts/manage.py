#!/usr/bin/env python3
"""Install Xen locally, or stage it without touching the current desktop."""
# SPDX-License-Identifier: GPL-3.0-or-later
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import xml.etree.ElementTree as ET

import boot_menu

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.2"
WALLPAPER = "XenNorth"
WALLPAPER_IMAGE = "2688x1512.jpg"
COMPONENTS = {
    "color-schemes": "color-schemes",
    "plasma/look-and-feel": "plasma/look-and-feel",
    "plasma/desktoptheme": "plasma/desktoptheme",
    "plasma/plasmoids": "plasma/plasmoids",
    "aurorae": "aurorae/themes",
    "konsole": "konsole",
    "kate": "org.kde.syntax-highlighting/themes",
    "yakuake": "yakuake/skins",
    "wallpapers": "wallpapers",
}
SETTINGS = [
    ("kdeglobals", "KDE", "DefaultLightLookAndFeel", "org.xen.desktop"),
    ("kdeglobals", "KDE", "DefaultDarkLookAndFeel", "org.xen.dark.desktop"),
    ("kwinrc", "Plugins", "blurEnabled", "true"),
    ("Kvantum/kvantum.kvconfig", "General", "theme", "Xen"),
    ("kcminputrc", "Keyboard", "NumLock", "0"),  # 0 turns NumLock on at Plasma startup
]
# Personal preferences: written only while unset, never over an existing choice.
UNSET_ONLY = {("kcminputrc", "Keyboard", "NumLock")}
PLYMOUTH_TARGET = Path("/usr/share/plymouth/themes/xen")
# The login screen runs as its own user and cannot read wallpapers inside a home directory.
LOGIN_TARGET = Path("/usr/share/xen-theme/XenNorth")
# Files in /etc/plasmalogin.conf.d lose to the distribution's own defaults, so use the
# main file, as System Settings does.
LOGIN_CONFIG = Path("/etc/plasmalogin.conf")
SDDM_THEMES = Path("/usr/share/sddm/themes")
# The file System Settings writes, so the theme can also be changed there.
SDDM_CONFIG = Path("/etc/sddm.conf.d/kde_settings.conf")
SDDM_MAIN_CONFIG = Path("/etc/sddm.conf")
DISPLAY_MANAGER = Path("/etc/systemd/system/display-manager.service")
BETTER_BLUR = "kwin/effects/plugins/better_blur_dx.so"
NOT_APPLICABLE = 3  # Exit status for a part that this computer does not use.


def xdg(variable, fallback):
    return Path(os.environ.get(variable) or Path.home() / fallback).expanduser().absolute()


def digest(path):
    """Hash relative paths, content and links without following directory links."""
    h = hashlib.sha256()
    paths = [path] if path.is_file() or path.is_symlink() else sorted(path.rglob("*"))
    for p in paths:
        if p.is_dir() and not p.is_symlink():
            continue
        h.update(str(p.relative_to(path) if p != path else ".").encode())
        h.update(b"link:" + os.readlink(p).encode() if p.is_symlink() else b"file:" + p.read_bytes())
    return h.hexdigest()


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        shutil.copytree(source, target, symlinks=True)
    else:
        shutil.copy2(source, target)


def contained(path, base):
    if not path.resolve().is_relative_to(base.resolve()):
        raise ValueError(f"Refusing a path outside {base}: {path}")


def has_qt_plugin(pattern):
    """Look for a Qt 6 plugin file, such as styles/libkvantum.so, in the usual plugin roots."""
    roots = [Path(p) for p in os.environ.get("QT_PLUGIN_PATH", "").split(os.pathsep) if p]
    for library in [Path("/usr/lib"), Path("/usr/lib64"), Path("/usr/local/lib"), Path("/usr/local/lib64")]:
        roots += [library / "qt6/plugins"]
        roots += list(library.glob("*-linux-gnu/qt6/plugins"))
    return any(list(root.glob(pattern)) for root in roots)


def aurorae_plugin():
    """Prefer the SVG provider used by the decoration picker on recent Plasma."""
    v2 = has_qt_plugin("org.kde.kdecoration*/org.kde.kwin.aurorae.v2.so")
    return "org.kde.kwin.aurorae.v2" if v2 else "org.kde.kwin.aurorae"


def keeps_own_widget(target, recorded):
    """Leave a working Plasma 6 widget alone unless it is the copy Xen installed.

    Plasma 5 packages share the same ID but cannot load in Plasma 6, so those are replaced.
    """
    try:
        metadata = json.loads((target / "metadata.json").read_text())
    except (OSError, ValueError):
        return False
    return (str(metadata.get("X-Plasma-API-Minimum-Version", "")).startswith("6")
            and digest(target) != recorded)


def assemble(share, config):
    """Create the full offline payload; shared by installation and tests."""
    paths = []
    for source, target in COMPONENTS.items():
        for p in sorted((ROOT / source).iterdir()):
            out = share / target / p.name
            copy(p, out)
            if source == "plasma/look-and-feel":
                defaults = out / "contents/defaults"
                defaults.write_text(defaults.read_text().replace(
                    "library=org.kde.kwin.aurorae.v2", "library=" + aurorae_plugin()))
            paths.append(out)
    with tarfile.open(ROOT / "icons/Xen-Icons.tar.xz") as archive:
        archive.extractall(share / "icons", filter="data")
    paths += [share / "icons/Xen", share / "icons/XenDark"]
    # The installed copy of this script, and the module it imports, restores settings and
    # uninstalls without a checkout.
    for source, target in [(ROOT / "components/kvantum/Xen", config / "Kvantum/Xen"),
                           (ROOT / "licenses", share / "xen-theme/licenses"),
                           (ROOT / "scripts/manage.py", share / "xen-theme/manage.py"),
                           (ROOT / "scripts/boot_menu.py", share / "xen-theme/boot_menu.py")]:
        copy(source, target)
        paths.append(target)
    return paths


def install(share, config, extra=()):
    """Install every component; extra adds (source, path below share) pairs."""
    stamp = time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns() % 1000000:06d}"
    manifest = {"version": VERSION, "share": str(share), "config": str(config), "entries": []}
    path = share / "xen-theme/install-manifest.json"
    recorded = {}
    if path.exists():
        recorded = {(e["area"], e["path"]): e["sha256"] for e in json.loads(path.read_text())["entries"]}
    with tempfile.TemporaryDirectory(prefix="xen-install-") as tmp:
        stage = Path(tmp)
        plans = []
        for source in assemble(stage / "share", stage / "config"):
            area = "share" if source.is_relative_to(stage / "share") else "config"
            base = share if area == "share" else config
            relative = source.relative_to(stage / area)
            target = base / relative
            contained(target, base)
            plans.append((source, target, area, str(relative)))
        plans += [(source, share / relative, "share", relative) for source, relative in extra]
        for source, target, area, relative in plans:
            if (relative.startswith("plasma/plasmoids/")
                    and keeps_own_widget(target, recorded.get((area, relative)))):
                print(f"Kept your existing widget: {target}")
                continue
            content_hash = digest(source)
            entry = {"area": area, "path": relative, "sha256": content_hash}
            if target.exists() or target.is_symlink():
                if digest(target) == content_hash:
                    manifest["entries"].append(entry)
                    continue
                backup = share / "xen-theme/backups" / stamp / area / relative
                contained(backup, share)
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(target), backup)
                print(f"Backup: {backup}")
            copy(source, target)
            manifest["entries"].append(entry)
        # Keep tracking extras from an earlier full setup, so uninstall still removes them.
        handled = {(area, relative) for _, _, area, relative in plans}
        manifest["entries"] += [{"area": area, "path": relative, "sha256": sha} for (area, relative), sha
                                in recorded.items() if (area, relative) not in handled]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Installed Xen and Xen Dark in {share}")
    print(f"Installed paired Kvantum assets in {config / 'Kvantum/Xen'}")


def read_registry(path):
    """Read one KDE Store registry, the list from which Plasma knows what is installed."""
    if not path.exists() or not path.read_text().strip():
        return ET.Element("hotnewstuffregistry")
    root = ET.parse(path).getroot()
    if root.tag != "hotnewstuffregistry":
        raise ValueError(f"Unexpected content in {path}")
    return root


def write_registry(path, root):
    ET.indent(root, " ")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE khotnewstuff3>\n'
                    + ET.tostring(root, encoding="unicode") + "\n")


def register_store(share):
    """Tell Plasma's Get New windows that the store versions of these components are installed.

    They do not look at the theme folders. Without this, every component is offered as if it
    were missing, and Yakuake installs a second copy of the skins.
    """
    manifest = json.loads((share / "xen-theme/install-manifest.json").read_text())
    managed = {e["path"] for e in manifest["entries"] if e["area"] == "share"}
    registries = {}
    for identifier, item in json.loads((ROOT / "store.json").read_text()).items():
        if managed.issuperset(item["files"]):
            registries.setdefault(item["registry"], {})[identifier] = item
    for name, items in registries.items():
        path = share / "knewstuff3" / f"{name}.knsregistry"
        try:
            root = read_registry(path)
        except (ValueError, ET.ParseError) as error:
            print(f"Skipped the KDE Store registry {path}: {error}")
            continue
        for stuff in list(root):
            if item := items.get(stuff.findtext("id")):
                files = {Path((f.text or "").removesuffix("*")) for f in stuff.findall("installedfile")}
                if any(f.exists() for f in files - {share / relative for relative in item["files"]}):
                    del items[stuff.findtext("id")]  # A separate copy from the store, as Yakuake makes.
                else:
                    root.remove(stuff)
        if not items:
            continue
        for identifier, item in items.items():
            page = f"https://store.kde.org/p/{identifier}"
            stuff = ET.SubElement(root, "stuff", category=item["category"])
            values = [("name", item["name"]), ("providerid", "api.kde-look.org"), ("author", item["author"]),
                      ("homepage", page), ("version", item["version"])]
            for relative in item["files"]:
                target = share / relative
                # The store marks a KPackage with "/" and an unpacked folder with "/*".
                suffix = "" if target.is_file() else "/" if relative.startswith("plasma/") else "/*"
                values.append(("installedfile", f"{target}{suffix}"))
            values += [("id", identifier), ("releasedate", item["date"]), ("preview", item["preview"]),
                       ("payload", page), ("status", "installed")]
            for key, value in values:
                ET.SubElement(stuff, key).text = value
        write_registry(path, root)


def unregister_store(share, removed):
    """Forget store entries whose files were all removed by uninstall."""
    for path in (share / "knewstuff3").glob("*.knsregistry"):
        if path.is_symlink():
            continue  # An alias of another registry in the same folder.
        try:
            root = read_registry(path)
        except (ValueError, ET.ParseError):
            continue
        gone = [stuff for stuff in root if (files := stuff.findall("installedfile"))
                and all(Path((f.text or "").removesuffix("*")) in removed for f in files)]
        for stuff in gone:
            root.remove(stuff)
        if gone:
            write_registry(path, root)


def kconfig(path, group, key):
    """Build kreadconfig6/kwriteconfig6 arguments; nested groups are given as a list."""
    groups = [group] if isinstance(group, str) else group
    return ["--file", str(path), *(arg for name in groups for arg in ("--group", name)), "--key", key]


def read_setting(path, group, key, default=""):
    return subprocess.check_output(["kreadconfig6", *kconfig(path, group, key), "--default", default],
                                   text=True).rstrip("\n")


def write_settings(config, state, settings):
    """Write settings and record the previous values for restore-settings."""
    for command in ("kwriteconfig6", "kreadconfig6"):
        if not shutil.which(command):
            raise RuntimeError(f"{command} is required to configure Plasma 6.")
    record = state / "settings.json"
    previous = json.loads(record.read_text()) if record.exists() else []
    known = {(r["file"], str(r["group"]), r["key"]): r for r in previous}
    state.mkdir(parents=True, exist_ok=True)
    for filename, group, key, value in settings:
        path = config / filename
        sentinel = "__XEN_UNSET_9B765B__"
        old = read_setting(path, group, key, sentinel)
        if (filename, str(group), key) in UNSET_ONLY and old != sentinel:
            continue
        entry = known.get((filename, str(group), key))
        if entry is None:
            previous.append({"file": filename, "group": group, "key": key,
                             "old": None if old == sentinel else old, "set": value})
        else:
            entry["set"] = value
        record.write_text(json.dumps(previous, indent=2) + "\n")
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["kwriteconfig6", "--notify", *kconfig(path, group, key), value], check=True)


def reconfigure_kwin():
    return bool(shutil.which("qdbus6")) and subprocess.run(
        ["qdbus6", "org.kde.KWin", "/KWin", "reconfigure"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def configure(config, state):
    if not (config / "Kvantum/Xen/Xen.kvconfig").is_file():
        raise RuntimeError("Install Xen before configuring it.")
    settings, blur = SETTINGS, "enabled KWin blur"
    if has_qt_plugin(BETTER_BLUR) and shutil.which("kreadconfig6") \
            and read_setting(config / "kwinrc", "Plugins", "better_blur_dxEnabled") == "true":
        # Running KWin's own blur next to Better Blur DX blurs every window twice.
        settings, blur = [s for s in SETTINGS if s[2] != "blurEnabled"], "kept Better Blur DX"
    write_settings(config, state, settings)
    if not reconfigure_kwin():
        print("KWin is not reachable; the blur setting will take effect at the next session start.")
    print(f"Registered the native light/dark pair and Kvantum; {blur}; enabled NumLock at startup if it was unset.")


def apply(config, variant, reset_layout=False):
    """Apply Xen or Xen Dark; "auto" keeps the current light or dark appearance."""
    tool = shutil.which("plasma-apply-lookandfeel")
    if not tool:
        raise RuntimeError("plasma-apply-lookandfeel is required to apply a Global Theme.")
    if variant == "auto":
        variant = "dark" if is_dark(config) else "light"
    package, name = ("org.xen.dark.desktop", "Xen Dark") if variant == "dark" else ("org.xen.desktop", "Xen")
    command = [tool, "--apply", package]
    # Plasma 6.6+ disables scheduled light/dark switching on --apply unless asked to keep it.
    if "--keep-auto" in subprocess.run([tool, "--help"], capture_output=True, text=True).stdout:
        command.append("--keep-auto")
    if reset_layout:
        command.append("--resetLayout")
    if subprocess.run(command).returncode:
        print(f"Could not apply {name} now. Select it in System Settings > Colors & Themes > Global Theme.")
        return False
    print(f"Applied {name}. Restart open applications to load the Kvantum style.")
    return True


def is_dark(config):
    """Classify the active color scheme by the luminance of its window background."""
    value = subprocess.run(["kreadconfig6", "--file", str(config / "kdeglobals"), "--group", "Colors:Window",
                            "--key", "BackgroundNormal"], capture_output=True, text=True).stdout.strip()
    try:
        red, green, blue = (int(part) for part in value.split(",")[:3])
    except ValueError:
        return False  # No colors written yet: Plasma's default Breeze is light.
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue < 128


def restore_settings(config, state):
    record = state / "settings.json"
    if not record.exists():
        print("No Xen settings backup found.")
        return
    for item in json.loads(record.read_text()):
        common = kconfig(config / item["file"], item["group"], item["key"])
        current = subprocess.check_output(["kreadconfig6", *common], text=True).rstrip("\n")
        if current != item["set"]:
            print(f"Kept modified setting: {item['file']} / {item['key']}")
            continue
        tail = ["--delete"] if item["old"] is None else [item["old"]]
        subprocess.run(["kwriteconfig6", "--notify", *common, *tail], check=True)
    record.unlink()
    print("Restored settings that were still set by Xen.")


def uninstall(share, config):
    path = share / "xen-theme/install-manifest.json"
    if not path.exists():
        raise RuntimeError("No Xen installation manifest found.")
    manifest = json.loads(path.read_text())
    if manifest["share"] != str(share) or manifest["config"] != str(config):
        raise RuntimeError("The installation paths do not match the manifest.")
    kept, removed = [], set()
    for entry in manifest["entries"]:
        base = share if entry["area"] == "share" else config
        target = base / entry["path"]
        contained(target, base)
        if not target.exists() and not target.is_symlink():
            removed.add(target)
            continue
        if digest(target) != entry["sha256"]:
            print(f"Kept edited component: {target}")
            kept.append(entry)
            continue
        removed.add(target)
        if target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        else:
            target.unlink()
    unregister_store(share, removed)
    if kept:
        manifest["entries"] = kept
        path.write_text(json.dumps(manifest, indent=2) + "\n")
    else:
        path.unlink()
    print("Removed unmodified Xen files; retained backups and edited components.")


def copy_system_tree(source, target):
    if target.exists() or target.is_symlink():
        shutil.rmtree(target)
    copy(source, target)
    os.chmod(target, 0o755)
    for item in target.rglob("*"):
        if not item.is_symlink():
            os.chmod(item, 0o755 if item.is_dir() else 0o644)


def install_plymouth(apply_theme=False):
    if os.geteuid() != 0:
        raise RuntimeError("Installing the Plymouth boot splash requires root: sudo python3 scripts/manage.py install-plymouth")
    source = ROOT / "plymouth/xen"
    if not (source / "xen.plymouth").is_file():
        raise RuntimeError("Missing plymouth/xen/xen.plymouth in the repository.")
    copy_system_tree(source, PLYMOUTH_TARGET)
    print(f"Installed Xen Plymouth theme in {PLYMOUTH_TARGET}")
    if apply_theme:
        tool = shutil.which("plymouth-set-default-theme")
        if not tool:
            raise RuntimeError("plymouth-set-default-theme was not found.")
        subprocess.run([tool, "-R", "xen"], check=True)
        print("Applied Xen as the default Plymouth theme and rebuilt initramfs.")
    else:
        print("Select Xen in System Settings > Colors & Themes > Boot Splash Screen, or run: sudo plymouth-set-default-theme -R xen")


def uninstall_plymouth():
    if os.geteuid() != 0:
        raise RuntimeError("Removing the Plymouth boot splash requires root: sudo python3 scripts/manage.py uninstall-plymouth")
    if PLYMOUTH_TARGET.exists():
        shutil.rmtree(PLYMOUTH_TARGET)
        print(f"Removed {PLYMOUTH_TARGET}")
    else:
        print("Xen Plymouth theme is not installed.")


def login_manager():
    """Return the active login manager if Xen supports it; others can be installed next to it."""
    name = os.path.basename(os.path.realpath(DISPLAY_MANAGER)).removesuffix(".service")
    return name if name in {"plasmalogin", "sddm"} and Path("/usr/bin", name).exists() else None


def sddm_config():
    """Return the file that decides the SDDM theme: SDDM reads them in order and the last one wins."""
    folder = SDDM_CONFIG.parent
    later = [p for p in folder.glob("*") if not p.name.startswith(".") and p.name.casefold() > SDDM_CONFIG.name]
    unset = "__XEN_UNSET_9B765B__"
    chosen = SDDM_CONFIG
    for path in [*sorted(later, key=lambda p: p.name.casefold()), SDDM_MAIN_CONFIG]:
        if path.is_file() and read_setting(path, "Theme", "Current", unset) != unset:
            chosen = path
    return chosen


def install_sddm(wallpaper):
    """Install the Xen SDDM theme, which is Breeze with the Xen wallpaper, and select it."""
    if not (SDDM_THEMES / "breeze/Main.qml").is_file():
        raise boot_menu.NotApplicable("The Xen login screen needs KDE's Breeze theme for SDDM "
                                      "(the package sddm-theme-breeze on Debian and Ubuntu).")
    target = SDDM_THEMES / "xen"
    copy_system_tree(ROOT / "sddm/xen", target)
    shutil.copyfile(wallpaper, target / "background.jpg")
    os.chmod(target / "background.jpg", 0o644)
    config = sddm_config()
    created = [p for p in (config.parent, config) if not p.exists()]
    write_settings(Path("/etc"), LOGIN_TARGET.parent, [(str(config.relative_to("/etc")), "Theme", "Current", "xen")])
    for path in created:
        os.chmod(path, 0o755 if path.is_dir() else 0o644)
    print(f"SDDM now uses the login screen in {target} (set in {config})")


def install_login(variant):
    """Show the Xen wallpaper on the login screen of Plasma Login Manager or SDDM."""
    if os.geteuid() != 0:
        raise RuntimeError("Changing the login screen requires root: sudo python3 scripts/manage.py install-login")
    manager = login_manager()
    if not manager:
        raise boot_menu.NotApplicable("This computer uses neither Plasma Login Manager nor SDDM.")
    image = f"contents/images{'_dark' if variant != 'light' else ''}/{WALLPAPER_IMAGE}"
    source = ROOT / "wallpapers" / WALLPAPER
    if not (source / image).is_file():
        raise RuntimeError(f"Missing {source / image}")
    if manager == "sddm":
        install_sddm(source / image)
        return
    copy_system_tree(source, LOGIN_TARGET)
    os.chmod(LOGIN_TARGET.parent, 0o755)
    write_settings(LOGIN_CONFIG.parent, LOGIN_TARGET.parent, [
        (LOGIN_CONFIG.name, "Greeter", "WallpaperPluginId", "org.kde.image"),
        (LOGIN_CONFIG.name, ["Greeter", "Wallpaper", "org.kde.image", "General"], "Image", (LOGIN_TARGET / image).as_uri()),
    ])
    os.chmod(LOGIN_CONFIG, 0o644)
    old = LOGIN_TARGET.parent / "North"  # The copy that Xen 1.1 used
    if old.is_dir():
        shutil.rmtree(old)
    print(f"The login screen now uses {LOGIN_TARGET / image}")


def uninstall_login():
    if os.geteuid() != 0:
        raise RuntimeError("Changing the login screen requires root: sudo python3 scripts/manage.py uninstall-login")
    restore_settings(LOGIN_CONFIG.parent, LOGIN_TARGET.parent)
    for path in (SDDM_THEMES / "xen", LOGIN_TARGET.parent):
        if path.exists():
            shutil.rmtree(path)
    print("Removed the Xen login screen.")


def main():
    parser = argparse.ArgumentParser(
        description="Manage Xen and Xen Dark KDE Plasma 6 theme components and integration settings.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""actions:
  install              Install all user-level Xen components (use --configure / --apply)
  configure            Register Light/Dark pair, Kvantum theme, KWin blur, NumLock
  restore-settings     Restore settings written by Xen (keeps personal edits)
  uninstall            Remove unmodified Xen files tracked by install-manifest.json
  install-plymouth     Install Xen boot splash in /usr/share/plymouth/themes/xen (root)
  uninstall-plymouth   Remove Xen boot splash from /usr/share/plymouth/themes/xen (root)
  install-login        Use the Xen wallpaper on the login screen: Plasma Login Manager or SDDM (root)
  uninstall-login      Return to the previous login screen (root)
  install-limine       Give the Limine boot menu the Xen look, keeping its entries (root)
  uninstall-limine     Return to the previous look of the boot menu (root)

examples:
  python3 scripts/manage.py install --configure --apply=dark
  python3 scripts/manage.py install --prefix /tmp/xen-preview
  sudo python3 scripts/manage.py install-plymouth --apply-plymouth
  python3 scripts/manage.py restore-settings && python3 scripts/manage.py uninstall""",
    )
    parser.add_argument("action", choices=["install", "configure", "restore-settings", "uninstall",
                                           "install-plymouth", "uninstall-plymouth", "install-login", "uninstall-login",
                                           "install-limine", "uninstall-limine"])
    parser.add_argument("--prefix", type=Path, help="Stage under PREFIX/share and PREFIX/config without changing session settings")
    parser.add_argument("--configure", action="store_true", help="Also register the light/dark pair, Kvantum and blur")
    parser.add_argument("--apply", nargs="?", const="auto", choices=["auto", "light", "dark"],
                        help="Also configure Plasma and apply Xen (light) or Xen Dark; auto follows the current appearance")
    parser.add_argument("--apply-plymouth", action="store_true",
                        help="With install-plymouth, set xen as the default Plymouth theme and rebuild initramfs")
    parser.add_argument("--variant", choices=["dark", "light"], default="dark",
                        help="With install-login and install-limine, choose the dark (default) or light look")
    args = parser.parse_args()
    if args.action == "install-plymouth":
        install_plymouth(apply_theme=args.apply_plymouth)
        return
    if args.action == "uninstall-plymouth":
        uninstall_plymouth()
        return
    if args.action == "install-login":
        install_login(args.variant)
        return
    if args.action == "uninstall-login":
        uninstall_login()
        return
    if args.action == "install-limine":
        boot_menu.install(args.variant)
        return
    if args.action == "uninstall-limine":
        boot_menu.uninstall()
        return
    if args.prefix and (args.configure or args.apply or args.action in {"configure", "restore-settings"}):
        parser.error("Configuration cannot be combined with --prefix.")
    if (args.configure or args.apply) and args.action != "install":
        parser.error("--configure and --apply are only valid with install.")
    args.configure = args.configure or bool(args.apply)
    share = args.prefix.absolute() / "share" if args.prefix else xdg("XDG_DATA_HOME", ".local/share")
    config = args.prefix.absolute() / "config" if args.prefix else xdg("XDG_CONFIG_HOME", ".config")
    state = xdg("XDG_STATE_HOME", ".local/state") / "xen-theme"
    if args.action == "install":
        install(share, config)
        if not args.prefix:
            register_store(share)
        if args.configure:
            configure(config, state)
        elif not args.prefix:
            print("Enable native switching and blur with: python3 scripts/manage.py configure")
        if args.apply:
            apply(config, args.apply)
        elif args.configure:
            print("Select Xen or Xen Dark in System Settings > Colors & Themes > Global Theme.")
    elif args.action == "configure":
        configure(config, state)
        print("Select Xen or Xen Dark in System Settings > Colors & Themes > Global Theme.")
    elif args.action == "restore-settings":
        restore_settings(config, state)
    else:
        uninstall(share, config)


if __name__ == "__main__":
    try:
        main()
    except boot_menu.NotApplicable as reason:
        print(f"Not changed: {reason}", file=sys.stderr)
        sys.exit(NOT_APPLICABLE)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, tarfile.TarError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
