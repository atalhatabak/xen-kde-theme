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

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0"
COMPONENTS = {
    "color-schemes": "color-schemes",
    "plasma/look-and-feel": "plasma/look-and-feel",
    "plasma/desktoptheme": "plasma/desktoptheme",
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
]
PLYMOUTH_TARGET = Path("/usr/share/plymouth/themes/xen")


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


def aurorae_plugin():
    """Prefer the SVG provider used by the decoration picker on recent Plasma."""
    roots = [Path(p) for p in os.environ.get("QT_PLUGIN_PATH", "").split(os.pathsep) if p]
    for library in [Path("/usr/lib"), Path("/usr/lib64"), Path("/usr/local/lib")]:
        roots += [library / "qt6/plugins"]
        roots += list(library.glob("*-linux-gnu/qt6/plugins"))
    for root in roots:
        if list(root.glob("org.kde.kdecoration*/org.kde.kwin.aurorae.v2.so")):
            return "org.kde.kwin.aurorae.v2"
    return "org.kde.kwin.aurorae"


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
    # The installed copy of this script lets quick-install users restore settings
    # and uninstall without keeping a checkout.
    for source, target in [(ROOT / "components/kvantum/Xen", config / "Kvantum/Xen"),
                           (ROOT / "licenses", share / "xen-theme/licenses"),
                           (ROOT / "scripts/manage.py", share / "xen-theme/manage.py")]:
        copy(source, target)
        paths.append(target)
    return paths


def install(share, config):
    stamp = time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns() % 1000000:06d}"
    manifest = {"version": VERSION, "share": str(share), "config": str(config), "entries": []}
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
        for source, target, area, relative in plans:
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
    path = share / "xen-theme/install-manifest.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Installed Xen and Xen Dark in {share}")
    print(f"Installed paired Kvantum assets in {config / 'Kvantum/Xen'}")


def configure(config, state):
    for command in ("kwriteconfig6", "kreadconfig6"):
        if not shutil.which(command):
            raise RuntimeError(f"{command} is required to configure Plasma 6.")
    if not (config / "Kvantum/Xen/Xen.kvconfig").is_file():
        raise RuntimeError("Install Xen before configuring it.")
    record = state / "settings.json"
    previous = json.loads(record.read_text()) if record.exists() else []
    known = {(r["file"], r["group"], r["key"]) for r in previous}
    state.mkdir(parents=True, exist_ok=True)
    for filename, group, key, value in SETTINGS:
        path = config / filename
        if (filename, group, key) not in known:
            sentinel = "__XEN_UNSET_9B765B__"
            old = subprocess.check_output(["kreadconfig6", "--file", str(path), "--group", group,
                                           "--key", key, "--default", sentinel], text=True).rstrip("\n")
            previous.append({"file": filename, "group": group, "key": key,
                             "old": None if old == sentinel else old, "set": value})
            record.write_text(json.dumps(previous, indent=2) + "\n")
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["kwriteconfig6", "--notify", "--file", str(path), "--group", group,
                        "--key", key, value], check=True)
    if shutil.which("qdbus6"):
        result = subprocess.run(["qdbus6", "org.kde.KWin", "/KWin", "reconfigure"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode:
            print("KWin is not reachable; the blur setting will take effect at the next session start.")
    print("Registered the native light/dark pair and Kvantum; enabled KWin blur.")


def apply(config, variant):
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
    if subprocess.run(command).returncode:
        print(f"Could not apply {name} now. Select it in System Settings > Colors & Themes > Global Theme.")
        return
    print(f"Applied {name}. Restart open applications to load the Kvantum style.")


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
        common = ["--file", str(config / item["file"]), "--group", item["group"], "--key", item["key"]]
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
    kept = []
    for entry in manifest["entries"]:
        base = share if entry["area"] == "share" else config
        target = base / entry["path"]
        contained(target, base)
        if not target.exists() and not target.is_symlink():
            continue
        if digest(target) != entry["sha256"]:
            print(f"Kept edited component: {target}")
            kept.append(entry)
        elif target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        else:
            target.unlink()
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


def main():
    parser = argparse.ArgumentParser(
        description="Manage Xen and Xen Dark KDE Plasma 6 theme components and integration settings.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""actions:
  install              Install all user-level Xen components (use --configure / --apply)
  configure            Register Light/Dark pair, Kvantum theme, and KWin blur
  restore-settings     Restore settings written by Xen (keeps personal edits)
  uninstall            Remove unmodified Xen files tracked by install-manifest.json
  install-plymouth     Install Xen boot splash in /usr/share/plymouth/themes/xen (root)
  uninstall-plymouth   Remove Xen boot splash from /usr/share/plymouth/themes/xen (root)

examples:
  python3 scripts/manage.py install --configure --apply=dark
  python3 scripts/manage.py install --prefix /tmp/xen-preview
  sudo python3 scripts/manage.py install-plymouth --apply-plymouth
  python3 scripts/manage.py restore-settings && python3 scripts/manage.py uninstall""",
    )
    parser.add_argument("action", choices=["install", "configure", "restore-settings", "uninstall",
                                           "install-plymouth", "uninstall-plymouth"])
    parser.add_argument("--prefix", type=Path, help="Stage under PREFIX/share and PREFIX/config without changing session settings")
    parser.add_argument("--configure", action="store_true", help="Also register the light/dark pair, Kvantum and blur")
    parser.add_argument("--apply", nargs="?", const="auto", choices=["auto", "light", "dark"],
                        help="Also configure Plasma and apply Xen (light) or Xen Dark; auto follows the current appearance")
    parser.add_argument("--apply-plymouth", action="store_true",
                        help="With install-plymouth, set xen as the default Plymouth theme and rebuild initramfs")
    args = parser.parse_args()
    if args.action == "install-plymouth":
        install_plymouth(apply_theme=args.apply_plymouth)
        return
    if args.action == "uninstall-plymouth":
        uninstall_plymouth()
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
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, tarfile.TarError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
