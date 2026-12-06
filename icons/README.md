# Xen icons

`Xen-Icons.tar.xz` contains complete `Xen/` and `XenDark/` icon themes, including editable SVG source, aliases, index files and upstream license notices. It is not a wrapper that depends on an installed Breeze icon theme. The standard `hicolor` fallback covers application-provided icons.

The SVG archive keeps roughly 40,000 files and aliases out of the top-level Git tree. The installer extracts it locally with Python's safe data filter. The source is Breeze Icons 6.30.0; blue and neutral shades are mapped to muted slate accents and neutral Xen colors, while individual application branding is otherwise retained. See `sources.json` and `licenses/Breeze-Icons-LGPL-3.0.txt`.

To edit icons:

```sh
mkdir -p build/icons
tar -xJf icons/Xen-Icons.tar.xz -C build/icons
# Edit SVGs or index.theme under build/icons/Xen and build/icons/XenDark.
python3 scripts/repack-icons.py build/icons
make check
```

Repacking updates the archive checksum in `sources.json`. Keep all upstream notices when redistributing.
