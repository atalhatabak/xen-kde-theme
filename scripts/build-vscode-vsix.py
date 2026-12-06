#!/usr/bin/env python3
"""Build a deterministic VS Code .vsix package for Xen Theme without npm/vsce."""
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXT_DIR = ROOT / "extras/vscode/xen-theme"
OUT_VSIX = ROOT / "extras/vscode/xen-theme-1.0.0.vsix"

CONTENT_TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json" />
  <Default Extension=".md" ContentType="text/markdown" />
  <Default Extension=".txt" ContentType="text/plain" />
  <Default Extension=".vsixmanifest" ContentType="text/xml" />
</Types>
"""


def manifest_xml(pkg):
    return f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="{pkg['name']}" Version="{pkg['version']}" Publisher="{pkg['publisher']}" />
    <DisplayName>{pkg['displayName']}</DisplayName>
    <Description xml:space="preserve">{pkg['description']}</Description>
    <Tags>theme,color-theme,kde,plasma,dark,light</Tags>
    <Categories>Themes</Categories>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="{pkg['engines']['vscode']}" />
      <Property Id="Microsoft.VisualStudio.Services.Links.Source" Value="{pkg['repository']['url']}" />
    </Properties>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code" />
  </Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
  </Assets>
</PackageManifest>
"""


def main():
    pkg = json.loads((EXT_DIR / "package.json").read_text())
    with zipfile.ZipFile(OUT_VSIX, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        def write_entry(arcname, data):
            info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, data)

        write_entry("[Content_Types].xml", CONTENT_TYPES.encode("utf-8"))
        write_entry("extension.vsixmanifest", manifest_xml(pkg).encode("utf-8"))
        for path in sorted(EXT_DIR.rglob("*")):
            if path.is_file():
                rel = path.relative_to(EXT_DIR).as_posix()
                write_entry(f"extension/{rel}", path.read_bytes())
    print(f"Built {OUT_VSIX.relative_to(ROOT)} ({OUT_VSIX.stat().st_size} bytes).")


if __name__ == "__main__":
    main()
