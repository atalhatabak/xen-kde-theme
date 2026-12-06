#!/usr/bin/env python3
"""Repack an edited directory containing Xen/ and XenDark/ SVG icon themes."""
# SPDX-License-Identifier: GPL-3.0-or-later
import argparse
import hashlib
import json
from pathlib import Path

from package import archive
from manage import ROOT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
args = parser.parse_args()
for name in ["Xen", "XenDark"]:
    if not (args.source / name / "index.theme").is_file():
        parser.error(f"Missing {name}/index.theme")
    for p in (args.source / name).rglob("*"):
        if p.is_symlink() and (not p.exists() or not p.resolve().is_relative_to(args.source.resolve())):
            parser.error(f"Broken or external icon link: {p}")
target = ROOT / "icons/Xen-Icons.tar.xz"
archive(target, [(args.source / name, name) for name in ["Xen", "XenDark"]])
sources = ROOT / "sources.json"
data = json.loads(sources.read_text())
data["archives"]["icons/Xen-Icons.tar.xz"] = hashlib.sha256(target.read_bytes()).hexdigest()
sources.write_text(json.dumps(data, indent=2) + "\n")
print(f"Repacked {target.name}; updated sources.json")
