#!/usr/bin/env python3
"""Build the deterministic complete bundle and one archive per KDE Store category."""
# SPDX-License-Identifier: GPL-3.0-or-later
import hashlib
import io
from pathlib import Path
import shutil
import subprocess
import tarfile

from manage import ROOT, VERSION, WALLPAPER

DIST = ROOT / "dist"
LICENSES = (ROOT / "licenses", "licenses")
# Used only when building outside a Git checkout, such as from an extracted release.
EXCLUDED = {".git", ".github", ".gitignore", ".agents", ".codex", ".claude", "build", "dist", "__pycache__"}


def walk(source):
    """List a directory tree without descending into linked directories."""
    if source.is_dir() and not source.is_symlink():
        return [source] + sorted(source.rglob("*"))
    return [source]


def archive(path, entries):
    with tarfile.open(path, "w:xz", preset=6) as out:
        for source, name in entries:
            for p in walk(source):
                relative = p.relative_to(source)
                if "__pycache__" in relative.parts or p.suffix == ".pyc":
                    continue
                target = str(Path(name) / relative) if p != source else str(name)
                info = out.gettarinfo(str(p), arcname=target)
                info.uid = info.gid = 0
                info.uname = info.gname = "root"
                info.mtime = 0
                executable = p.name.endswith(".sh") or (p.parent.name == "scripts" and p.suffix == ".py")
                info.mode = 0o755 if info.isdir() or executable else 0o644
                if info.isfile():
                    out.addfile(info, io.BytesIO(p.read_bytes()))
                else:
                    out.addfile(info)


def release_files():
    """Files that belong in the public release: tracked and new, but not ignored."""
    try:
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                capture_output=True, check=True).stdout.decode().split("\0")
    except (OSError, subprocess.CalledProcessError):
        return [p for p in sorted(ROOT.iterdir()) if p.name not in EXCLUDED]
    paths = {ROOT / name for name in listed if name}
    return sorted(p for p in paths if (p.exists() or p.is_symlink()) and not p.relative_to(ROOT).parts[0].startswith(".git"))


def main():
    DIST.mkdir(exist_ok=True)
    for stale in list(DIST.glob("*.tar.xz")) + [DIST / "SHA256SUMS"]:
        if stale.exists():
            stale.unlink()
    artifacts = []

    def build(name, entries):
        path = DIST / name
        archive(path, entries)
        artifacts.append(path)

    bundle = Path(f"Xen-{VERSION}")
    build(f"Xen-{VERSION}.tar.xz", [(p, bundle / p.relative_to(ROOT)) for p in release_files()])
    # KDE Store archives. KPackage categories take one package per archive.
    for name, identifier in [("Xen", "org.xen.desktop"), ("XenDark", "org.xen.dark.desktop")]:
        package = ROOT / "plasma/look-and-feel" / identifier
        build(f"{name}-GlobalTheme.tar.xz", [(p, p.name) for p in sorted(package.iterdir())] + [LICENSES])
        style = ROOT / "plasma/desktoptheme" / name
        build(f"{name}-PlasmaStyle.tar.xz", [(p, p.name) for p in sorted(style.iterdir())] + [LICENSES])
    build("Xen-Aurorae.tar.xz", [(ROOT / "aurorae/Xen", "Xen"), (ROOT / "aurorae/XenDark", "XenDark")])
    build("Xen-ColorSchemes.tar.xz", [(p, p.name) for p in sorted((ROOT / "color-schemes").glob("*.colors"))])
    build("Xen-Konsole.tar.xz", [(p, p.name) for p in sorted((ROOT / "konsole").glob("*.colorscheme"))])
    build("Xen-Kate.tar.xz", [(p, p.name) for p in sorted((ROOT / "kate").glob("*.theme"))])
    build("Xen-Yakuake.tar.xz", [(ROOT / "yakuake/Xen", "Xen"), (ROOT / "yakuake/XenDark", "XenDark"), LICENSES])
    build("Xen-Kvantum.tar.xz", [(ROOT / "components/kvantum/Xen", "Xen"), LICENSES])
    # One folder, so the store unpacks it as wallpapers/XenNorth, the name the Global Themes use.
    build("Xen-Wallpaper.tar.xz", [(ROOT / "wallpapers" / WALLPAPER, WALLPAPER)])
    build("Xen-Plymouth.tar.xz", [(ROOT / "plymouth/xen", "xen"), LICENSES])
    icons = DIST / "Xen-Icons.tar.xz"
    shutil.copyfile(ROOT / "icons/Xen-Icons.tar.xz", icons)
    artifacts.append(icons)

    checksums = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in artifacts)
    (DIST / "SHA256SUMS").write_text(checksums)
    for p in artifacts:
        print(f"dist/{p.name} ({p.stat().st_size / 1024 / 1024:.2f} MiB)")


if __name__ == "__main__":
    main()
