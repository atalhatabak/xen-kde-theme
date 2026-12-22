#!/usr/bin/env python3
"""Refresh store.json from the public KDE Store pages. Run this after every store upload."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

STORE = Path(__file__).resolve().parents[1] / "store.json"
API = "https://api.kde-look.org/ocs/v1/content/data/"


def fetch(identifier):
    request = urllib.request.Request(API + identifier, headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(request, timeout=20) as reply:
        content = ET.fromstring(reply.read()).find(".//content")
    if content is None:
        raise SystemExit(f"Store entry {identifier} was not found.")
    # Plasma compares exactly these two values, version and date, to decide about updates.
    return {"name": content.findtext("name"), "author": content.findtext("personid"),
            "category": content.findtext("typeid"), "version": content.findtext("version"),
            "date": content.findtext("changed")[:10], "preview": content.findtext("smallpreviewpic1") or ""}


def main():
    store = json.loads(STORE.read_text())
    with ThreadPoolExecutor(8) as pool:
        for (identifier, item), online in zip(store.items(), pool.map(fetch, store)):
            for key in ("version", "date"):
                if item.get(key) != online[key]:
                    print(f"{online['name']} ({identifier}): {key} {item.get(key)} -> {online[key]}")
            item.update(online)
    STORE.write_text(json.dumps(store, indent=2, ensure_ascii=False) + "\n")
    print(f"Updated {STORE.name} with {len(store)} store entries.")


if __name__ == "__main__":
    main()
