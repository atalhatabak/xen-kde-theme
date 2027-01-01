#!/usr/bin/env python3
"""Ask what to install and install it. install.sh checks the requirements and starts this."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid

import manage
from manage import BETTER_BLUR, ROOT, digest, has_qt_plugin, read_setting, write_settings, xdg

YAKUAKE_FIX = "yakuake-fullscreen-fix"
BETTER_BLUR_SOURCE = "https://github.com/xarblu/kwin-effects-better-blur-dx"
# Applications that draw opaque windows, so only a window rule shows the blur behind them: their
# desktop files, by package or distribution.
TRANSLUCENT = {
    "VS Code": ["com.microsoft.VSCode.desktop", "code.desktop", "visual-studio-code.desktop"],
    "VSCodium": ["codium.desktop", "vscodium.desktop", "com.vscodium.codium.desktop"],
    "Obsidian": ["obsidian.desktop", "md.obsidian.Obsidian.desktop"],
    "Discord": ["discord.desktop", "com.discordapp.Discord.desktop"],
    "Claude": ["com.anthropic.Claude.desktop", "claude-desktop.desktop"],
}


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


def plasma_version():
    """Return the version as numbers, such as (6, 8), or None if it is unknown."""
    for path in map(Path, ("/usr/share/wayland-sessions/plasma.desktop", "/usr/share/xsessions/plasmax11.desktop")):
        text = path.read_text(errors="replace") if path.is_file() else ""
        if version := re.search(r"^X-KDE-PluginInfo-Version=(\d+)\.(\d+)", text, re.M):
            return int(version[1]), int(version[2])
    # Starting plasmashell loads the whole shell, which fails on some computers.
    output = subprocess.run(["plasmashell", "--version"], capture_output=True, text=True,
                            env={**os.environ, "QT_QPA_PLATFORM": "offscreen"}).stdout
    version = re.search(r"(\d+)\.(\d+)", output)
    return (int(version[1]), int(version[2])) if version else None


def better_blur_help():
    """Explain how to install Better Blur DX on this distribution."""
    if (plasma_version() or (6, 5)) < (6, 5):
        return "Better Blur DX does not support this version of Plasma, so KWin's own blur is used."
    if "arch" in distribution():
        helper = "yay" if shutil.which("yay") and not shutil.which("paru") else "paru"
        return f"To install Better Blur DX:\n    {helper} -S kwin-effects-better-blur-dx"
    if "fedora" in distribution() and not Path("/run/ostree-booted").exists():
        return ("To install Better Blur DX:\n    sudo dnf copr enable infinality/kwin-effects-better-blur-dx\n"
                "    sudo dnf install kwin-effects-better-blur-dx")
    return ("This distribution has no package for Better Blur DX. You can build it, and again after every "
            f"KWin update:\n    {BETTER_BLUR_SOURCE}")


def choose(question, answers, default):
    """Ask until the answer is one of answers, a word -> result mapping. Enter means default."""
    while True:
        answer = input(question + (f" [{default}] " if default else " ")).strip().lower() or default
        if answer in answers:
            return answers[answer]
        print(f"Please answer with one of: {', '.join(filter(None, answers))}")


def confirm(question):
    return choose(question + " (y/n)", {"y": True, "n": False, "yes": True, "no": False}, "y")


def system_tool(name):
    """Find a command, also in the system folders some distributions keep out of a user's PATH."""
    return shutil.which(name, path=os.environ.get("PATH", os.defpath) + ":/usr/sbin:/sbin")


def read_only_system():
    return bool(os.statvfs("/usr").f_flag & os.ST_RDONLY)


def require_writable_system():
    if read_only_system():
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
        self.results = []
        self.reset_layout = True
        self.select(variant)
        self.share = xdg("XDG_DATA_HOME", ".local/share")
        self.config = xdg("XDG_CONFIG_HOME", ".config")
        self.state = xdg("XDG_STATE_HOME", ".local/state") / "xen-theme"
        self.backups = self.state / "backups" / time.strftime("%Y%m%d-%H%M%S")

    def select(self, variant):
        self.variant = variant
        self.theme = "Xen" if variant == "light" else "XenDark"
        self.title = "Xen" if variant == "light" else "Xen Dark"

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

    def better_blur(self):
        """Better Blur DX effect"""
        if has_qt_plugin(BETTER_BLUR):
            return
        helper = shutil.which("paru") or shutil.which("yay")
        if "arch" not in distribution() or not helper:
            raise Skip("KWin's own blur is used instead. " + better_blur_help())
        if subprocess.run([helper, "-S", "--needed", "--noconfirm", "kwin-effects-better-blur-dx"]).returncode:
            raise RuntimeError("the package was not installed, so KWin's own blur is used")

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
        command = ["sudo", sys.executable, "-B", str(ROOT / "scripts/manage.py"), *arguments]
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
            group = "Effect-better-blur-dx"
            settings = [
                ("kwinrc", "Plugins", "better_blur_dxEnabled", "true"),
                ("kwinrc", "Plugins", "blurEnabled", "false"),
            ]
            # Applications such as Dolphin ask for blur themselves. List those that cannot, unless the
            # user chose to blur everything except the list.
            if read_setting(self.config / "kwinrc", group, "BlurNonMatching") != "true":
                classes = [c for c in read_setting(self.config / "kwinrc", group, "WindowClasses").splitlines() if c]
                added = [c for c in self.translucent_apps().values() if c not in classes]
                if added:
                    settings.append(("kwinrc", group, "WindowClasses", "\n".join(classes + added)))
            write_settings(self.config, self.state, settings)
        manage.configure(self.config, self.state)
        return "Better Blur DX" if better else "KWin's own blur"

    def rules(self):
        """Window rules for blur"""
        if not has_qt_plugin(BETTER_BLUR):
            raise Skip("needs Better Blur DX")
        found = self.translucent_apps()
        if not found:
            raise Skip("none of these is installed: " + ", ".join(TRANSLUCENT))
        for name, window in found.items():
            self.window_rule(f"Xen: translucent {name}", window, [
                ("opacityactive", "85"), ("opacityactiverule", "2"),
                ("opacityinactive", "85"), ("opacityinactiverule", "2")])
        return ", ".join(found)

    @staticmethod
    def translucent_apps():
        return {name: window for name, files in TRANSLUCENT.items() if (window := window_class(files))}

    def window_rule(self, description, window_class, settings):
        path = self.config / "kwinrulesrc"
        lines = path.read_text().splitlines() if path.exists() else []
        if any(line.startswith("wmclass=") and window_class in line.removeprefix("wmclass=").split() for line in lines):
            return  # Keep the rule from an earlier run, or the user's own one.
        rule = str(uuid.uuid4())
        for key, value in [("Description", description), ("wmclass", window_class), ("wmclassmatch", "1"), *settings]:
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
        if "Yakuake" in found:
            # On Wayland, Yakuake cannot place itself on all virtual desktops and activities. Its shortcut
            # would switch back to the desktop where it was first opened. 3 means "apply initially".
            self.window_rule("Xen: Yakuake on all desktops and activities", "org.kde.yakuake", [
                ("desktops", r"\0"), ("desktopsrule", "3"),
                ("activity", "00000000-0000-0000-0000-000000000000"), ("activityrule", "3")])
            manage.reconfigure_kwin()
        return " and ".join(found)

    def lock_screen(self):
        """Lock screen wallpaper"""
        write_settings(self.config, self.state, [
            ("kscreenlockerrc", "Greeter", "WallpaperPlugin", "org.kde.image"),
            ("kscreenlockerrc", ["Greeter", "Wallpaper", "org.kde.image", "General"], "Image",
             (self.share / "wallpapers" / manage.WALLPAPER).as_uri() + "/"),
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

    def vaults(self):
        """Return the folders of the known Obsidian vaults."""
        lists = [self.config / "obsidian/obsidian.json",
                 Path.home() / ".var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json"]
        vaults = {vault["path"] for path in lists if path.exists()
                  for vault in json.loads(path.read_text()).get("vaults", {}).values()}
        return [Path(v) for v in sorted(vaults) if (Path(v) / ".obsidian").is_dir()]

    def obsidian(self):
        """Obsidian"""
        vaults = self.vaults()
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
        """Global Theme"""
        if not self.reset_layout:
            if not manage.apply(self.config, self.variant):
                raise RuntimeError("the Global Theme was not applied; run this inside a Plasma session")
            return f"{self.title}, without the desktop layout"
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
        return f"{self.title} with the desktop layout"

    def update(self):
        """Integration with Plasma"""
        # Set up each part only once: later changes are the user's. Better Blur DX can arrive after Xen.
        record = self.state / "settings.json"
        known = {entry["key"] for entry in json.loads(record.read_text())} if record.exists() else set()
        if has_qt_plugin(BETTER_BLUR) and "better_blur_dxEnabled" not in known:
            self.blur()
            try:
                self.rules()
            except Skip:
                pass  # None of the applications is installed.
            return "set up Better Blur DX"
        if known:
            return "already set up, your settings were kept"
        manage.configure(self.config, self.state)
        return "registered the light/dark pair, Kvantum and blur"

    def run(self, steps):
        for step in steps:
            name = step.__doc__
            print(f"\n==> {name}", flush=True)
            try:
                self.results.append(("done", name, step() or ""))
            except Skip as reason:
                self.results.append(("skipped", name, str(reason)))
            except Exception as error:  # One broken step must not stop the rest; the summary reports it.
                self.results.append(("FAILED", name, str(error)))

    def system_parts(self):
        """Return the parts that need root and exist on this computer, with a description."""
        parts = []
        manager = {"plasmalogin": "Plasma Login Manager", "sddm": "SDDM"}.get(manage.login_manager())
        if manager and not read_only_system():
            parts.append((self.login, f"Login screen ({manager})"))
        if system_tool("plymouth-set-default-theme") and not read_only_system():
            parts.append((self.plymouth, "Boot splash (Plymouth), rebuilds the initramfs"))
        if system_tool("limine"):
            parts.append((self.limine, "Limine boot menu, your entries stay as they are"))
        return parts

    def summary(self):
        print("\nSummary")
        for status, name, detail in self.results:
            print(f"  {status:8} {name}" + (f": {detail}" if detail else ""))
        return all(status != "FAILED" for status, _, _ in self.results)


def ask_mode(title, installed):
    print(f"""
What should be installed?
  1  Recommended: everything, with {title}
     Replaces your panels and desktop widgets. The old ones are backed up.
  2  Choose each part
  3  {"Only update the Xen files, keep my desktop as it is" if installed else "Only the files, I choose the theme in System Settings"}""")
    return choose("Your choice", {"1": "recommended", "2": "choose", "3": "update"}, "3" if installed else "1")


def explain_better_blur():
    """Tell what is missing without Better Blur DX. Return False to stop and install it first."""
    print(f"""
Better Blur DX is not installed (optional).
KWin's own blur does not reach applications such as VS Code, Obsidian and Discord.
Better Blur DX does. Xen sets it up if it is installed.
{better_blur_help()}""")
    if (plasma_version() or (6, 5)) < (6, 5):
        return True
    return choose("Press Enter to continue without it, or q to stop here", {"": True, "q": False}, "")


def ask_steps(setup, variant_given):
    """Ask about each part that this computer has and return the steps to run."""
    print()
    if not variant_given:
        setup.select("light" if choose("Light or dark? (light/dark)", {"light": True, "dark": False}, "dark") else "dark")
    setup.reset_layout = confirm("Replace the panels and desktop widgets with the Xen layout?")
    steps = [setup.themes, setup.blur]
    apps = setup.translucent_apps() if has_qt_plugin(BETTER_BLUR) else {}
    if apps and confirm(f"Make these windows slightly transparent: {', '.join(apps)}?"):
        steps.append(setup.rules)
    for step, found, question in [
            (setup.terminals, shutil.which("konsole") or shutil.which("yakuake"), "Use the Xen look in Konsole and Yakuake?"),
            (setup.lock_screen, True, "Use the Xen wallpaper on the lock screen?"),
            (setup.vscode, shutil.which("code") or shutil.which("codium"), "Use the Xen theme in VS Code or VSCodium?"),
            (setup.obsidian, setup.vaults(), "Use the Xen theme in Obsidian?")]:
        if found and confirm(question):
            steps.append(step)
    return [*steps, setup.desktop]


def ask_system_parts(parts):
    """Ask which of the parts that need root to change."""
    print("\nThese need your sudo password:")
    for _, title in parts:
        print(f"  - {title}")
    answer = choose("Change them too? y = all, n = none, c = choose", {"y": "all", "n": "none", "c": "choose"}, "y")
    if answer == "choose":
        return [step for step, title in parts if confirm(title + "?")]
    return [step for step, _ in parts] if answer == "all" else []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["ask", "yes", "full", "update"])
    parser.add_argument("variant", choices=["dark", "light"])
    parser.add_argument("--system", action="store_true", help="Also change the parts that need root")
    args = parser.parse_args()
    setup = Setup(args.variant)
    mode = args.mode
    steps = [setup.themes, setup.blur, setup.rules, setup.terminals, setup.lock_screen, setup.vscode, setup.obsidian,
             setup.desktop]
    if mode == "ask":
        mode = ask_mode(setup.title, (setup.share / "xen-theme/install-manifest.json").exists())
        if mode != "update" and not has_qt_plugin(BETTER_BLUR) and not explain_better_blur():
            sys.exit("Nothing was changed.")
        if mode == "choose":
            steps = ask_steps(setup, args.variant == "light")
    if mode == "update":
        setup.run([setup.themes, setup.update])
        complete = setup.summary()
        print("\nClose and reopen System Settings and your applications to load the new files.")
        sys.exit(0 if complete else 1)

    parts = setup.system_parts()
    if mode == "full":
        # Root first, so sudo asks for the password only once, at the start.
        setup.run([setup.better_blur, setup.login, setup.plymouth, setup.limine, *steps])
    else:
        setup.run(steps)
        if args.system:
            setup.run([step for step, _ in parts])
        elif parts and args.mode == "ask":
            try:
                setup.run(ask_system_parts(parts))
            except (EOFError, KeyboardInterrupt):
                print("\nThese parts were not changed.")
    complete = setup.summary()
    if args.mode == "yes" and parts and not args.system:
        print("\nNot changed, because they need root (use --yes --system): " + ", ".join(title for _, title in parts))
    print("\nLog out and back in once so every application and the window blur use the new settings.")
    sys.exit(0 if complete else 1)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nStopped.")
