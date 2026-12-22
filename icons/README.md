# Xen icons

`Xen-Icons.tar.xz` contains complete `Xen/` and `XenDark/` icon themes, including editable SVG source, aliases, index files and upstream license notices. It is not a wrapper that depends on an installed Breeze icon theme. The standard `hicolor` fallback covers application-provided icons.

The SVG archive keeps roughly 40,000 files and aliases out of the top-level Git tree. The installer extracts it locally with Python's safe data filter. The source is Breeze Icons 6.30.0; blue and neutral shades are mapped to muted slate accents and neutral Xen colors, while individual application branding is otherwise retained. See `sources.json` and `licenses/Breeze-Icons-LGPL-3.0.txt`.

## Xen logo

The folded X of the splash screens is available as an icon for launchers, menus and your own shortcuts. In any Plasma icon field, search for the name:

| Icon name | Use |
| --- | --- |
| `xen-logo` | The logo in color. Xen Dark has a light version, Xen a dark one |
| `xen-logo-symbolic` | One color that follows the text color, for any background |
| `start-here-xen` | Alias of `xen-logo`, used by the application launcher in the Xen layout |

Each size from 16 to 96 pixels has its own drawing with corners on whole pixels, so the icon stays sharp on the panel. For use outside an icon theme, take [xen-logo-dark.svg](xen-logo-dark.svg) (for dark backgrounds) or [xen-logo-light.svg](xen-logo-light.svg) (for light backgrounds). The logo is original Xen artwork under GPL-3.0-or-later. `scripts/render-logo.py` generates all of these files.

## Editing

To edit icons:

```sh
mkdir -p build/icons
tar -xJf icons/Xen-Icons.tar.xz -C build/icons
# Edit SVGs or index.theme under build/icons/Xen and build/icons/XenDark.
python3 scripts/render-logo.py build/icons     # only after changing the logo
python3 scripts/repack-icons.py build/icons
make check
```

Repacking updates the archive checksum in `sources.json`. Keep all upstream notices when redistributing.
