#!/usr/bin/env python3
"""Install and apply everything Xen offers on this machine: ./install.sh --full"""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

import manage
from manage import BETTER_BLUR, ROOT, digest, has_qt_plugin, read_setting, write_settings, xdg

YAKUAKE_FIX = "yakuake-fullscreen-fix"
BETTER_BLUR_SOURCE = "https://github.com/xarblu/kwin-effects-better-blur-dx"
# Desktop files of the applications that get a window rule, by package or distribution.
VSCODE = ["com.microsoft.VSCode.desktop", "code.desktop", "visual-studio-code.desktop"]
OBSIDIAN = ["obsidian.desktop", "md.obsidian.Obsidian.desktop"]
KVANTUM = [
    ("pacman", ["-S", "--needed", "--noconfirm", "kvantum"]),
    ("apt-get", ["install", "-y", "qt6-style-kvantum"]),
    ("dnf", ["install", "-y", "kvantum"]),
    ("zypper", ["--non-interactive", "install", "kvantum-qt6"]),
]
SUMMARY = """This applies every part of Xen ({title}) to this user and this computer:

  - installs Kvantum, and on Arch-based systems Better Blur DX when paru or yay is available
  - installs all themes and applies {title}
  - REPLACES your panels and desktop widgets with the Xen layout (the old layout is backed up)
  - sets up Konsole, Yakuake, the lock screen, VS Code and existing Obsidian vaults
  - uses sudo for the boot splash, the login screen and the look of the Limine boot menu

Parts that this computer does not have are skipped and listed at the end.
"""


class Skip(Exception):
    """A step that does not apply to this machine."""


def distribution():
    """Return the ID of this distribution and of those it is based on."""
    try:
        lines = Path("/etc/os-release").read_text().splitlines()
    except OSError:
        return set()
    values = dict(line.split("=", 1) for line in lines if "=" in line)
    return set(" ".join(values.get(name, "").strip("\"'") for name in ("ID", "ID_LIKE")).split())


def system_tool(name):
    """Find a command, also in the system folders some distributions keep out of a user's PATH."""
    return shutil.which(name, path=os.environ.get("PATH", os.defpath) + ":/usr/sbin:/sbin")


def require_writable_system():
    if os.statvfs("/usr").f_flag & os.ST_RDONLY:
        raise Skip("the system partition of this distribution is read-only")


def window_class(names):
    """Return the window class of the first installed application, or None."""
    folders = [xdg("XDG_DATA_HOME", ".local/share"), Path.home() / ".local/share/flatpak/exports/share"]
    folders += map(Path, (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"))
    folders.append(Path("/var/lib/flatpak/exports/share"))
    for name in names:
        for folder in folders:
            path = folder / "applications" / name
            if path.is_file():
                lines = path.read_text(errors="replace").splitlines()
                return next((line.split("=", 1)[1].strip() for line in lines if line.startswith("StartupWMClass=")), path.stem)
    return None


class Setup:
    def __init__(self, variant):
        self.variant = variant
        self.theme = "Xen" if variant == "light" else "XenDark"
        self.title = "Xen" if variant == "light" else "Xen Dark"
        self.share = xdg("XDG_DATA_HOME", ".local/share")
        self.config = xdg("XDG_CONFIG_HOME", ".config")
        self.state = xdg("XDG_STATE_HOME", ".local/state") / "xen-theme"
        self.backups = self.state / "backups" / time.strftime("%Y%m%d-%H%M%S")

    def backup(self, path):
        target = self.backups / path.relative_to(path.anchor)
        target.parent.mkdir(parents=True, exist_ok=True)
        manage.copy(path, target)
        print(f"Backup: {target}")

    def set_json(self, path, key, value, indent):
        """Change one key of a JSON file, keeping everything else."""
        data = {}
        if path.exists() and path.read_text().strip():
            try:
                data = json.loads(path.read_text())
            except ValueError:
                raise Skip(f"{path} contains comments; set {key} to {value} there yourself") from None
            if data.get(key) == value:
                return
            self.backup(path)
        data[key] = value
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=indent, ensure_ascii=False) + "\n")

    # Steps, in order. The docstring is the name shown to the user.

    def kvantum(self):
        """Kvantum engine"""
        if has_qt_plugin("styles/libkvantum.so"):
            return
        require_writable_system()
        for tool, arguments in KVANTUM:
            if shutil.which(tool):
                subprocess.run(["sudo", tool, *arguments], check=True)
                return
        raise Skip("no supported package manager; install Kvantum for Qt 6 yourself")

    def better_blur(self):
        """Better Blur DX effect"""
        if has_qt_plugin(BETTER_BLUR):
            return
        manual = f"KWin's own blur is used instead. To install Better Blur DX yourself, see {BETTER_BLUR_SOURCE} and run this again"
        if "arch" not in distribution() or not shutil.which("pacman"):
            raise Skip(f"installed automatically only on Arch-based systems. {manual}")
        helper = shutil.which("paru") or shutil.which("yay")
        if not helper:
            raise Skip(f"needs paru or yay. {manual}")
        subprocess.run([helper, "-S", "--needed", "kwin-effects-better-blur-dx"], check=True)

    def login(self):
        """Login screen"""
        if not manage.login_manager():
            raise Skip("this computer uses neither Plasma Login Manager nor SDDM")
        require_writable_system()
        self.root("install-login", "--variant", self.variant)

    def plymouth(self):
        """Boot splash"""
        tool = system_tool("plymouth-set-default-theme")
        if not tool:
            raise Skip("Plymouth is not installed")
        require_writable_system()
        current = subprocess.run([tool], capture_output=True, text=True).stdout.strip()
        if current == "xen" and manage.PLYMOUTH_TARGET.is_dir() \
                and digest(manage.PLYMOUTH_TARGET) == digest(ROOT / "plymouth/xen"):
            return  # Rebuilding the initramfs is slow and would change nothing.
        self.root("install-plymouth", "--apply-plymouth")

    def limine(self):
        """Limine boot menu"""
        if not system_tool("limine"):
            raise Skip("this computer does not use Limine")
        self.root("install-limine", "--variant", self.variant)

    def root(self, *arguments):
        command = ["sudo", sys.executable, str(ROOT / "scripts/manage.py"), *arguments]
        status = subprocess.run(command).returncode
        if status == manage.NOT_APPLICABLE:
            raise Skip("not changed; the reason is shown above")
        if status:
            raise subprocess.CalledProcessError(status, command)

    def themes(self):
        """Themes, widgets and Kvantum theme"""
        yakuake = [(ROOT / "extras/kwin" / YAKUAKE_FIX, f"kwin/scripts/{YAKUAKE_FIX}")]
        manage.install(self.share, self.config, yakuake if shutil.which("yakuake") else [])
        manage.register_store(self.share)

    def blur(self):
        """Window blur"""
        better = has_qt_plugin(BETTER_BLUR)
        if better:
            write_settings(self.config, self.state, [
                ("kwinrc", "Plugins", "better_blur_dxEnabled", "true"),
                ("kwinrc", "Plugins", "blurEnabled", "false"),
                ("kwinrc", "Effect-better-blur-dx", "BlurMatching", "false"),
                ("kwinrc", "Effect-better-blur-dx", "BlurNonMatching", "true"),
            ])
        manage.configure(self.config, self.state)
        if better:
            # Electron apps draw opaque windows, so they need a little transparency to show the blur.
            for name, files in [("VS Code", VSCODE), ("Obsidian", OBSIDIAN)]:
                if found := window_class(files):
                    self.opacity_rule(name, found)
        return "Better Blur DX" if better else "KWin's own blur"

    def opacity_rule(self, name, window_class):
        path = self.config / "kwinrulesrc"
        if path.exists() and f"wmclass={window_class}\n" in path.read_text():
            return  # Keep the user's own rule for this application.
        rule = str(uuid.uuid4())
        for key, value in [("Description", f"Xen: translucent {name}"), ("wmclass", window_class), ("wmclassmatch", "1"),
                           ("opacityactive", "85"), ("opacityactiverule", "2"),
                           ("opacityinactive", "85"), ("opacityinactiverule", "2")]:
            subprocess.run(["kwriteconfig6", *manage.kconfig(path, rule, key), value], check=True)
        # Plasma 6.8 finds rules by group. Older versions need this list; adding it next to
        # the newer "Order" key would make KWin delete every rule that is not listed.
        if not read_setting(path, "General", "Order"):
            rules = [r for r in read_setting(path, "General", "rules").split(",") if r] + [rule]
            subprocess.run(["kwriteconfig6", *manage.kconfig(path, "General", "rules"), ",".join(rules)], check=True)
            subprocess.run(["kwriteconfig6", *manage.kconfig(path, "General", "count"), str(len(rules))], check=True)

    def terminals(self):
        """Konsole and Yakuake"""
        found = [name for name in ("Konsole", "Yakuake") if shutil.which(name.lower())]
        if not found:
            raise Skip("not installed")
        profile = self.share / "konsole/Xen.profile"
        if not profile.exists():
            profile.write_text("[General]\nName=Xen\nParent=FALLBACK/\n")
        settings = [(str(profile), "Appearance", "ColorScheme", self.theme)]
        konsole = [("konsolerc", "Desktop Entry", "DefaultProfile", "Xen.profile")]
        yakuake = [
            ("yakuakerc", "Desktop Entry", "DefaultProfile", "Xen.profile"),
            ("yakuakerc", "Appearance", "Skin", self.theme),
            ("yakuakerc", "Appearance", "Translucency", "true"),
            ("yakuakerc", "Appearance", "BackgroundColorOpacity", "0"),
            ("yakuakerc", "Appearance", "HideSkinBorders", "true"),
            ("yakuakerc", "Behavior", "RememberFullscreen", "true"),
            ("kwinrc", "Plugins", f"{YAKUAKE_FIX}Enabled", "true"),
        ]
        write_settings(self.config, self.state, settings + (konsole if "Konsole" in found else [])
                       + (yakuake if "Yakuake" in found else []))
        return " and ".join(found)

    def lock_screen(self):
        """Lock screen wallpaper"""
        write_settings(self.config, self.state, [
            ("kscreenlockerrc", "Greeter", "WallpaperPlugin", "org.kde.image"),
            ("kscreenlockerrc", ["Greeter", "Wallpaper", "org.kde.image", "General"], "Image",
             (self.share / "wallpapers/North").as_uri() + "/"),
        ])

    def vscode(self):
        """VS Code"""
        editors = [(tool, folder) for tool, folder in [("code", "Code"), ("codium", "VSCodium")] if shutil.which(tool)]
        if not editors:
            raise Skip("not installed")
        for tool, folder in editors:
            subprocess.run([tool, "--install-extension", str(ROOT / "extras/vscode/xen-theme-1.0.0.vsix"), "--force"],
                           check=True)
            self.set_json(self.config / folder / "User/settings.json", "workbench.colorTheme",
                          "Xen Light" if self.variant == "light" else "Xen Dark", 4)

    def obsidian(self):
        """Obsidian"""
        lists = [self.config / "obsidian/obsidian.json",
                 Path.home() / ".var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json"]
        vaults = {vault["path"] for path in lists if path.exists()
                  for vault in json.loads(path.read_text()).get("vaults", {}).values()}
        vaults = [Path(v) for v in sorted(vaults) if (Path(v) / ".obsidian").is_dir()]
        if not vaults:
            raise Skip("no vault found; open one in Obsidian and run this again")
        source = ROOT / "extras/obsidian/Xen"
        for vault in vaults:
            target = vault / ".obsidian/themes/Xen"
            if not target.exists() or digest(target) != digest(source):
                if target.exists():
                    self.backup(target)
                    shutil.rmtree(target)
                manage.copy(source, target)
            self.set_json(vault / ".obsidian/appearance.json", "cssTheme", "Xen", 2)

    def desktop(self):
        """Global Theme and desktop layout"""
        # Plasma deletes the text of a desktop note together with its widget.
        for path in (self.config / "plasma-org.kde.plasma.desktop-appletsrc", self.config / "plasmashellrc",
                     self.share / "plasma_notes"):
            if path.exists():
                self.backup(path)
        if not manage.apply(self.config, self.variant, reset_layout=True):
            raise RuntimeError("the Global Theme was not applied; run this inside a Plasma session")
        manage.reconfigure_kwin()
        # Start once from the saved layout, as every login does. The layout itself only avoids the
        # blank system monitor on the tested Plasma 6.8; older versions may still need the restart.
        unit = ["systemctl", "--user"]
        if subprocess.run([*unit, "is-active", "--quiet", "plasma-plasmashell"], stderr=subprocess.DEVNULL).returncode == 0:
            time.sleep(5)  # Let Plasma Shell build and save the new layout first.
            subprocess.run([*unit, "restart", "plasma-plasmashell"], check=True)

    def run(self):
        steps = [self.kvantum, self.better_blur, self.login, self.plymouth, self.limine, self.themes, self.blur, self.terminals,
                 self.lock_screen, self.vscode, self.obsidian, self.desktop]
        results = []
        for step in steps:
            name = step.__doc__
            print(f"\n==> {name}", flush=True)
            try:
                results.append(("done", name, step() or ""))
            except Skip as reason:
                results.append(("skipped", name, str(reason)))
            except Exception as error:  # One broken step must not stop the rest; the summary reports it.
                results.append(("FAILED", name, str(error)))
        print("\nSummary")
        for status, name, detail in results:
            print(f"  {status:8} {name}" + (f": {detail}" if detail else ""))
        print("\nLog out and back in once so every application and the window blur use the new settings.")
        return all(status != "FAILED" for status, _, _ in results)


def main():
    parser = argparse.ArgumentParser(description="Install and apply everything Xen offers on this machine.")
    parser.add_argument("--full", nargs="?", const="dark", default="dark", choices=["dark", "light"])
    parser.add_argument("--yes", action="store_true", help="Do not ask for confirmation")
    args = parser.parse_args()
    if os.geteuid() == 0:
        sys.exit("Error: Run this as your normal desktop user; it calls sudo when needed.")
    try:
        version = subprocess.run(["plasmashell", "--version"], capture_output=True, text=True).stdout.split()[-1]
    except (OSError, IndexError):
        version = ""
    if not version.startswith("6."):
        sys.exit(f"Error: Xen needs KDE Plasma 6; found {version or 'no Plasma'}. Nothing was changed.")
    setup = Setup(args.full)
    print(SUMMARY.format(title=setup.title))
    if not args.yes:
        try:
            answer = input("Continue? [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in {"y", "yes", "e", "evet"}:
            sys.exit("Nothing was changed.")
    sys.exit(0 if setup.run() else 1)


if __name__ == "__main__":
    main()
