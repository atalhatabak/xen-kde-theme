"""Give the Limine boot menu the Xen look. Used by manage.py; never touches the menu entries."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import time

SOURCE = Path(__file__).resolve().parents[1] / "limine"
IMAGE = "xen-boot-menu.jpg"
RECORD = Path("/var/lib/xen-theme/boot-menu.json")
# The lock that limine-entry-tool and limine-snapper-sync hold while they write to the boot partition.
LOCK = Path("/run/lock/boot-partition.lock")
ENROLLED = re.compile(rb"\+\+CONFIG_B2SUM_SIGNATURE\+\+([0-9a-fA-F]{128})")


class NotApplicable(RuntimeError):
    """This computer does not use the part, or it is not safe to change here. Nothing was changed."""


def lock():
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    handle = open(LOCK, "a")
    for _ in range(60):
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except BlockingIOError:
            time.sleep(0.5)
    raise RuntimeError("Another program is still updating the boot partition. Try again later.")


def volumes():
    """Mounted partitions that may hold Limine, using the same places as limine-entry-tool."""
    places = ["/efi", "/boot", "/boot/efi", "/limine"]
    try:
        chosen = re.findall(r"^\s*ESP_PATH=[\"']?([^\"'\s#]+)", Path("/etc/default/limine").read_text(), re.M)
        places = chosen[-1:] + places
    except OSError:
        pass
    found = {}
    for place in map(Path, places):
        if place.is_mount():
            found.setdefault(place.stat().st_dev, place)
    return list(found.values())


def find_config():
    """Return the partition and the only Limine configuration on it."""
    found = []
    for volume in volumes():
        folders = [volume, volume / "limine", volume / "boot", volume / "boot/limine", *volume.glob("[Ee][Ff][Ii]/*")]
        paths = {(path.stat().st_dev, path.stat().st_ino): path
                 for path in (folder / "limine.conf" for folder in folders) if path.is_file()}
        found += [(volume, path) for path in paths.values()]
    if not found:
        raise NotApplicable("No limine.conf was found on a mounted boot partition.")
    if len(found) > 1:
        raise NotApplicable("More than one limine.conf was found, so it is unclear which one Limine reads: "
                           + ", ".join(str(path) for _, path in found))
    return found[0]


def check_not_enrolled():
    """With an enrolled checksum, Limine refuses to boot after any change to limine.conf."""
    for volume in volumes():
        for path in [*volume.rglob("*.[Ee][Ff][Ii]"), *volume.rglob("limine-bios.sys")]:
            if path.is_file() and path.stat().st_size < 4 << 20:  # Larger files are kernels, not Limine.
                for checksum in ENROLLED.findall(path.read_bytes()):
                    if checksum.strip(b"0"):
                        raise NotApplicable(f"{path} is locked to the current limine.conf by a checksum, "
                                           "so changing the menu could stop this computer from booting. Nothing was changed.")


def key(line):
    return line.partition(":")[0].strip().lower().replace("color", "colour")


def read(path):
    """Split a configuration into its global options and everything from the first menu entry on."""
    lines = path.read_bytes().decode("utf-8", "surrogateescape").split("\n")
    first = next((i for i, line in enumerate(lines) if line.lstrip().startswith("/")), len(lines))
    return lines[:first], lines[first:]


def write(path, head, entries):
    """Replace the file in one step, so that a power cut leaves either the old or the new one."""
    temporary = path.with_name(path.name + ".xen-new")
    try:
        with open(temporary, "wb") as out:
            out.write("\n".join(head + entries).encode("utf-8", "surrogateescape"))
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    folder = os.open(path.parent, os.O_RDONLY)
    os.fsync(folder)
    os.close(folder)


def load_record():
    try:
        return json.loads(RECORD.read_text())
    except (OSError, ValueError):
        return {"previous": [], "written": []}


def swap(head, remove, insert):
    """Replace the matching options, keeping the position of the first one."""
    at = next((i for i, line in enumerate(head) if remove(line)), 0)
    kept_before = [line for line in head[:at] if not remove(line)]
    return kept_before + insert + [line for line in head[at:] if not remove(line)]


def install(variant):
    if os.geteuid() != 0:
        raise RuntimeError("Changing the boot menu requires root: sudo python3 scripts/manage.py install-limine")
    image = SOURCE / f"xen-{variant}.jpg"
    checksum = hashlib.blake2b(image.read_bytes()).hexdigest()
    block = [line for line in (SOURCE / f"xen-{variant}.conf").read_text().splitlines() if line and line[0] != "#"]
    # Limine skips a wallpaper without a checksum when Secure Boot is enforced.
    block = [f"{line}#{checksum}" if key(line) == "wallpaper" else line for line in block]
    owned = {key(line) for line in block}
    with lock():
        volume, config = find_config()
        check_not_enrolled()
        head, entries = read(config)
        record = load_record()
        # Options that are not from an earlier Xen install are the ones to return to later.
        own = [line for line in head if key(line) in owned and line not in record["written"]]
        if not record["written"] and any(key(line) == "wallpaper" and IMAGE in line for line in own):
            own = []  # The Xen look is active but its record is lost, so the older look is unknown.
        changed = {key(line) for line in own}
        record = {"previous": [line for line in record["previous"] if key(line) not in changed] + own, "written": block}
        try:
            shutil.copyfile(image, volume / IMAGE)
            RECORD.parent.mkdir(parents=True, exist_ok=True)
            RECORD.write_text(json.dumps(record, indent=2) + "\n")
            write(config, swap(head, lambda line: key(line) in owned, block), entries)
        except OSError:
            if not any(key(line) == "wallpaper" and IMAGE in line for line in read(config)[0]):
                (volume / IMAGE).unlink(missing_ok=True)  # Do not leave half a file on a full boot partition.
            raise
    print(f"The Limine boot menu now uses the Xen look ({config}). The menu entries were not changed.")


def uninstall():
    if os.geteuid() != 0:
        raise RuntimeError("Changing the boot menu requires root: sudo python3 scripts/manage.py uninstall-limine")
    with lock():
        volume, config = find_config()
        check_not_enrolled()
        record = load_record()
        if not record["written"]:
            raise RuntimeError("There is no record of a Xen boot menu on this computer. Nothing was changed.")
        head, entries = read(config)
        # An option edited after the install belongs to the user and stays.
        edited = {key(line) for line in head if line not in record["written"]}
        previous = [line for line in record["previous"] if key(line) not in edited]
        write(config, swap(head, lambda line: line in record["written"], previous), entries)
        (volume / IMAGE).unlink(missing_ok=True)
        RECORD.unlink()
    print(f"Returned the Limine boot menu to its previous look ({config}).")
