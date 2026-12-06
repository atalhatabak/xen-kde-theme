# Xen Theme

**Xen KDE6 Global Theme** is a coordinated **Xen** (light) and **Xen Dark** theme family for KDE Plasma 6, maintained by **atalhatabak**. It features rounded surfaces, neutral charcoal and light colors with muted slate accents, translucent panels and Kvantum windows, matching splash and boot-splash themes, and native Plasma light/dark switching.

Project version: **1.0**<br>
Project author: **atalhatabak**

| Xen | Xen Dark |
| --- | --- |
| ![Xen desktop screenshot](docs/previews/Xen.png) | ![Xen Dark desktop screenshot](docs/previews/XenDark.png) |
| ![Xen splash screen](docs/previews/XenSplash.png) | ![Xen Dark splash screen](docs/previews/XenDarkSplash.png) |
| ![Xen window controls](docs/previews/XenDecoration.png) | ![Xen Dark window controls](docs/previews/XenDarkDecoration.png) |

## Included components

| System Settings page | Light | Dark | Repository source |
| --- | --- | --- | --- |
| Global Theme | Xen | Xen Dark | `plasma/look-and-feel/` |
| Colors | Xen | Xen Dark | `color-schemes/` |
| Plasma Style | Xen | Xen Dark | `plasma/desktoptheme/` |
| Window Decorations | Xen | Xen Dark | `aurorae/` |
| Icons | Xen | Xen Dark | `icons/Xen-Icons.tar.xz` (complete SVG collections) |
| Splash Screen | Xen | Xen Dark | `plasma/look-and-feel/*/contents/splash/` |
| Boot Splash Screen | Xen (optional, root) | Xen (shared) | `plymouth/xen/` |
| Application Style | Kvantum | Kvantum Dark | Paired Xen assets in `components/kvantum/Xen/` |
| Konsole appearance | Xen | Xen Dark | `konsole/` |
| Kate / KWrite syntax theme | Xen | Xen Dark | `kate/` |
| Yakuake Skin | Xen | Xen Dark | `yakuake/` |
| Desktop Layout (optional) | Xen | Xen Dark | `plasma/look-and-feel/*/contents/layouts/` |
| Wallpaper | North (default), Bamboo (optional) | North Dark (default), Bamboo Dark (optional) | `wallpapers/` |
| Third-party Extras (optional) | Obsidian, VS Code | Obsidian, VS Code | `extras/` ([setup guide](extras/README.md)) |

Applying the Global Theme with default **Appearance** settings applies the Xen Light/Dark wallpaper (`North`) and preserves your panels, widgets, desktop layout, titlebar button positions, pointers, system sounds, fonts, shortcuts and Konsole/Yakuake profiles.

If you also check **Desktop and window layout** in Global Theme settings, Xen applies its optional 33 px floating translucent bottom panel across connected screens (with a 2×2 virtual desktop pager and current-screen task manager), plus a top-left pie-chart system monitor and a top-centered `Modern Clock` widget (declared via `X-KPackage-Dependencies` for KDE Store installs, with a built-in fallback clock offline).

---

## Installation

### Requirements

- **KDE Plasma 6**, KWin and the Aurorae window decoration engine.
- **Qt 6 Kvantum** (required for translucent & blurred application windows — see [Kvantum & Blur Setup](#kvantum--blur-setup) below).
- **Python 3.12+** for the offline installer and safe archive extraction.
- **Plasma 6.6+** for native preferred light/dark theme pairing and scheduled switching; **6.7+** for the quick light/dark toggle in Brightness & Color. Earlier Plasma 6 versions can select **Xen** and **Xen Dark** manually.

### Option A: Quick install (recommended)

Run this in a terminal as your normal desktop user (not root):

```sh
curl -fsSL https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/quick-install.sh | sh
```

The quick installer downloads Xen from GitHub, installs the Qt 6 Kvantum engine via your package manager if it is missing (`pacman`, `apt`, `dnf` or `zypper`; `sudo` will prompt for your password), installs both Light and Dark variants (including the paired Kvantum theme), enables KWin Blur, registers native light/dark switching, and applies **Xen** or **Xen Dark** to match your current appearance. Restart open applications afterwards.

Options can be passed after `sh -s --`:

```sh
curl -fsSL https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/quick-install.sh | sh -s -- --dark
```

| Option | Effect |
| --- | --- |
| `--light` / `--dark` | Apply Xen or Xen Dark instead of following the current appearance |
| `--no-apply` | Install and configure without switching the current Global Theme |
| `--no-deps` | Do not install Kvantum automatically |
| `--ref v1.0` | Install a specific tag or branch |

### Option B: Manual install

1. Clone this repository (or download and extract `Xen-1.0.tar.xz` from [Releases](https://github.com/atalhatabak/xen-kde-theme/releases)):

   ```sh
   git clone https://github.com/atalhatabak/xen-kde-theme.git
   cd xen-kde-theme
   ```

2. Install **Qt 6 Kvantum** if it is not already installed (see [Kvantum & Blur Setup](#kvantum--blur-setup)).
3. Run the user installer (no root or network required):

   ```sh
   ./install.sh --apply        # install, configure and apply Xen or Xen Dark
   ./install.sh                # install and configure; choose the Global Theme yourself
   ```

   `--apply` follows your current light or dark appearance; pass `--apply=light` or `--apply=dark` to pick explicitly. To install files without modifying any desktop settings, run `python3 scripts/manage.py install` (and `python3 scripts/manage.py configure` later).

4. Apply the theme in **System Settings → Colors & Themes → Global Theme** (select **Xen** or **Xen Dark**; optionally check **Desktop and window layout** for the panel and desktop widgets), or via terminal:

   ```sh
   plasma-apply-lookandfeel -a org.xen.desktop
   plasma-apply-lookandfeel -a org.xen.dark.desktop
   ```

5. Restart open Qt applications (such as Dolphin and Konsole) so translucent blurred surfaces are recreated cleanly.

### Optional: Boot Splash Screen (Plymouth)

Plymouth themes live system-wide under `/usr/share/plymouth/themes/`, so installing the optional Xen boot splash requires root privileges:

```sh
sudo python3 scripts/manage.py install-plymouth
```

Then select **Xen** in **System Settings → Colors & Themes → Boot Splash Screen**, or pass `--apply-plymouth` to also run `plymouth-set-default-theme -R xen`. Remove it later with `sudo python3 scripts/manage.py uninstall-plymouth`.

---

## Kvantum & Blur Setup

Xen uses **Kvantum** to render translucent, frosted-glass Qt application windows (Dolphin, System Settings, KWrite, etc.) paired with KWin's **Blur** effect. The application-style engine is named **Kvantum** in KDE; **Xen** is the theme selected inside Kvantum.

### 1. Install the Qt 6 Kvantum engine

If you used `quick-install.sh`, Kvantum is already installed. Otherwise install it from your distribution's repositories:

| Distribution | Command |
| --- | --- |
| **Arch / CachyOS / EndeavourOS** | `sudo pacman -S kvantum` *(optional Qt 5: `kvantum-qt5`)* |
| **Debian / Ubuntu / KDE neon** | `sudo apt install qt6-style-kvantum` *(optional Qt 5: `qt5-style-kvantum`)* |
| **Fedora** | `sudo dnf install kvantum` |
| **openSUSE** | `sudo zypper install kvantum-qt6` *(optional Qt 5: `kvantum-qt5`)* |

### 2. Install and select the Xen Kvantum theme

- **With `quick-install.sh` or `./install.sh`:** Done automatically — the installer copies `components/kvantum/Xen/` to `~/.config/Kvantum/Xen/` and sets `theme=Xen` in `~/.config/Kvantum/kvantum.kvconfig`.
- **Manual / KDE Store install (`Xen-Kvantum.tar.xz`):**
  1. Copy `components/kvantum/Xen` to `~/.config/Kvantum/Xen` (or import the `Xen` folder in **Kvantum Manager → Install/Update Theme**).
  2. Open **Kvantum Manager → Change/Delete Theme**, select **Xen**, and click **Use this theme**.
  3. Keep Kvantum Manager's base theme on **Xen** (do not manually select `XenDark`): the **Xen** Global Theme sets `widgetStyle=kvantum` and **Xen Dark** sets `widgetStyle=kvantum-dark`, which automatically loads `XenDark.kvconfig` and `XenDark.svg` from the same `Xen/` folder on light/dark switches.

### 3. Enable KWin Blur and verify transparency

1. Open **System Settings → Window Management → Desktop Effects** and ensure **Blur** is enabled (`./install.sh` enables it automatically).
2. Restart open applications so Kvantum creates translucent blurred window surfaces.
3. For translucent panels, ensure your panel's **Opacity** is set to **Translucent** (an **Opaque** panel, or an **Adaptive** panel in its opaque state, suppresses panel transparency).

### Transparency & blur notes

- Light Plasma surfaces, Aurorae titlebars, Kvantum windows and Konsole use **68%** opacity; dark surfaces use **76%**. Menus stay more opaque (**80%** light / **86%** dark) so text remains legible over busy backdrops. Body text keeps at least **5:1** contrast even over pure black (light mode) or pure white (dark mode).
- Surface opacity is defined centrally in `palettes.json`; Xen does not overwrite your personal KWin blur-strength slider.
- Kvantum styles **Qt Widgets** applications. Qt Quick/Kirigami apps follow the KDE color scheme; GTK, browsers and Electron apps use their own rendering (see [Optional Extras](#optional-extras-obsidian--vs-code) below if you also want blurred Electron apps). Sandboxed apps (Flatpak/Snap) need access to the matching Kvantum runtime/theme.

---

## Optional Extras: Obsidian & VS Code

Companion themes matching Xen's exact Light and Dark palettes live in [`extras/`](extras/README.md). They are **completely optional** and are never installed or modified automatically by `./install.sh`.

### Obsidian theme

Copy `extras/obsidian/Xen` into your vault's `.obsidian/themes/` folder:

```sh
mkdir -p "/path/to/YourVault/.obsidian/themes"
cp -r extras/obsidian/Xen "/path/to/YourVault/.obsidian/themes/"
```

Then in Obsidian, open **Settings → Appearance → Themes** and select **Xen** (supports both Light and Dark modes).

### Visual Studio Code / VSCodium theme

Install the bundled `.vsix` extension (modern VS Code only lists extensions registered via `--install-extension`):

```sh
code --install-extension extras/vscode/xen-theme-1.0.0.vsix
# Or for VSCodium:
codium --install-extension extras/vscode/xen-theme-1.0.0.vsix
```

Then open the Command Palette (`Ctrl+Shift+P`) → **Preferences: Color Theme** → select **Xen Dark** or **Xen Light**.

### Optional: Blurring Obsidian & VS Code (Electron apps on Wayland)

Electron/Chromium applications do not natively request KWin background blur, so KDE's built-in **Blur** effect will not blur Obsidian or VS Code on its own. If you also want frosted-glass blur behind them:

1. **Install a KWin force-blur effect** such as [**`kwin-effects-better-blur-dx`**](https://github.com/xarblu/kwin-effects-better-blur-dx) (e.g. via AUR on Arch/CachyOS or Copr on Fedora).
2. **Switch the active blur effect** in **System Settings → Window Management → Desktop Effects**:
   - **Disable** KDE's built-in **Blur** (running both blur effects together causes conflicts/double-blur).
   - **Enable** **Better Blur DX** and open its settings (**Force blur** tab):
     - *Easiest:* select **Blur all except matching** and leave the class list empty (opaque apps like browsers remain unaffected while all translucent KDE and Electron apps blur automatically).
     - *Strict list:* select **Blur only matching** and add `md.obsidian.Obsidian` (or `obsidian`) and `code`, plus `dolphin`, `konsole`, `yakuake` if needed.
   - *(Note: third-party KWin C++ plugins must be rebuilt whenever KWin/Plasma receives a minor/major upgrade.)*
3. **Enable window translucency in the apps:**
   - **Obsidian:** turn on **Settings → Appearance → Translucent window** (keeps text 100% sharp; optionally fine-tune with a KWin Window Rule opacity around `80–85%`).
   - **VS Code:** open **System Settings → Window Management → Window Rules → Add New…**, match Window Class `code` (or `com.microsoft.VSCode`), and add **Active opacity** / **Inactive opacity** set to **Force** at `~85–90%`.

See [extras/README.md](extras/README.md) for additional details and packaging notes.

---

## Technical details

### Names and identifiers

| Variant | Display name | Theme ID | Global Theme ID |
| --- | --- | --- | --- |
| Light | Xen | `Xen` | `org.xen.desktop` |
| Dark | Xen Dark | `XenDark` | `org.xen.dark.desktop` |

This follows KDE's own Breeze / Breeze Dark (`BreezeDark`) convention.

### Window decorations and matching headers

Choose **Xen** or **Xen Dark** in Window Decorations. Their minimalist geometric controls and translucent titlebars use the same color and opacity as the matching Kvantum window. They are Aurorae themes, not a renamed native Breeze plugin. The installer selects the newer Aurorae SVG engine when available, with a legacy-engine fallback. Both JSON and Desktop Entry metadata are included because current KDE package loading and SVG-theme discovery use different metadata paths.

Applying either Xen Global Theme sets the window border size to **No Window Borders**. The titlebar remains visible. Selecting a window decoration on its own does not apply a Global Theme's border-size preference.

Window, header and titlebar color sets match, and Kvantum does not paint an additional toolbar/menubar tint. Dark backgrounds use `#15191F`, with neutral secondary surfaces and muted slate accents. If you manually select the native **Breeze** decoration, the base colors still match, but its opaque titlebar can look different from a translucent client area over wallpaper. Use the Xen decoration for matched translucency.

### How light/dark pairing works

The setup step writes KDE's `DefaultLightLookAndFeel` and `DefaultDarkLookAndFeel` keys in `kdeglobals`. Each Global Theme selects its matching colors, Plasma style, Aurorae decoration, icons and splash screen.

The Brightness & Color applet displays the active Global Theme name from Plasma's `LookAndFeelPackage` setting. If the appearance and that setting change but the displayed name stays on **Xen Dark**, the applet has retained an old label. Reopening the popup may not refresh it; restarting Plasma Shell reloads the applet. Xen's package metadata already has distinct names, so editing it cannot fix a stale applet state. See [PowerDevil's label binding](https://github.com/KDE/powerdevil/blob/Plasma/6.7/applets/brightness/DarkModeItem.qml).

Kvantum's base theme stays **Xen**. The light Global Theme selects `widgetStyle=kvantum`; the dark one selects `widgetStyle=kvantum-dark`. Kvantum then loads `XenDark.kvconfig` and `XenDark.svg` from the same `Xen/` directory. No polling service, timer or background switcher is needed. Existing application-specific Kvantum overrides are preserved.

### Release packages and KDE Store files

Run `make package` to create:

| File | Contents | KDE Store category |
| --- | --- | --- |
| `dist/Xen-1.0.tar.xz` | Complete offline bundle: both variants, every component, installers and licenses | Additional file on the Global Theme pages; GitHub release |
| `dist/Xen-GlobalTheme.tar.xz`, `dist/XenDark-GlobalTheme.tar.xz` | Global Theme (look-and-feel + Splash Screen) packages | Global Themes (Plasma 6) |
| `dist/Xen-PlasmaStyle.tar.xz`, `dist/XenDark-PlasmaStyle.tar.xz` | Plasma style packages | Plasma Themes |
| `dist/Xen-Aurorae.tar.xz` | Both window decorations | Aurorae Themes |
| `dist/Xen-ColorSchemes.tar.xz` | Both color schemes | Color Schemes |
| `dist/Xen-Icons.tar.xz` | Both icon themes | Icons |
| `dist/Xen-Kvantum.tar.xz` | Paired Xen and XenDark Kvantum artwork | Kvantum |
| `dist/Xen-Plymouth.tar.xz` | Xen boot splash theme | Plymouth Themes |
| `dist/Xen-Konsole.tar.xz` | Both Konsole color schemes | Konsole Color Schemes |
| `dist/Xen-Kate.tar.xz` | Both Kate / KWrite syntax themes | KSyntaxHighlighting Themes |
| `dist/Xen-Yakuake.tar.xz` | Both Yakuake skins | Yakuake Skins |
| `dist/SHA256SUMS` | Release checksums | — |

Each archive matches the format of the corresponding System Settings **Get New…** installer, so every component can be published and installed separately. A Global Theme installed from the KDE Store only installs the look-and-feel package (including the Splash Screen); add `X-KPackage-Dependencies` entries (`kns://...`) in `plasma/look-and-feel/*/metadata.json` once the sub-components have KDE Store content IDs so Plasma can pull them automatically. Kvantum and Plymouth still require separate installation (or the quick installer / complete bundle). Wallpapers are included only in the complete bundle.

For a separate local import of a Global Theme, use KDE's package tool (`--upgrade` if already present):

```sh
kpackagetool6 --type Plasma/LookAndFeel --install dist/Xen-GlobalTheme.tar.xz
kpackagetool6 --type Plasma/LookAndFeel --install dist/XenDark-GlobalTheme.tar.xz
```

## Validation and local testing

```sh
make check
./install.sh --prefix /tmp/xen-preview
make package
```

`--prefix` stages data in `PREFIX/share` and Kvantum artwork in `PREFIX/config`; it cannot be combined with configuration or `--apply`. It never applies the theme or registers it in your session.

`make check` validates component references, metadata and author credits, previews, all SVG sources, bundled icon links, normal-text palette contrast and license files.

## Updating and removing

To update, run the quick installer or `./install.sh` again, close and reopen System Settings, then switch to the other Xen Global Theme and back. Restart Dolphin and other open Qt applications to recreate translucent surfaces with the new opacity. The existing light/dark pairing remains registered.

Re-run the installer after pulling changes. Changed pre-existing Xen components are backed up under `$XDG_DATA_HOME/xen-theme/backups/` (normally `~/.local/share/xen-theme/backups/`). Identical components are left alone.

Before removing Xen, select another Global Theme and another application style or Kvantum family. Then:

```sh
python3 ~/.local/share/xen-theme/manage.py restore-settings
python3 ~/.local/share/xen-theme/manage.py uninstall
```

The installer keeps this copy of `manage.py` so removal works without a checkout; `python3 scripts/manage.py` works the same way from a checkout.

Configuration restoration only restores keys that still have the values written by Xen; subsequent personal changes are preserved. Uninstallation removes only components whose contents still match the installation manifest. Edited components and backups are kept. Konsole profiles or a wallpaper that you selected manually should also be changed manually.

XDG data, configuration and state directories are respected. The installer writes only Xen component roots; it does not replace `kdeglobals`, `kwinrc`, the existing Kvantum configuration, or other themes wholesale.

## Credits and attribution

Xen is created and maintained by **atalhatabak**. Xen's original code, metadata, color schemes, Konsole schemes, Kate syntax themes, Yakuake skins, Aurorae window decorations, Plasma splash screens, desktop layout script, Plymouth boot splash theme, Obsidian & VS Code companion themes, ambient backdrops and modifications are **GPL-3.0-or-later**. Each bundled third-party work keeps its original authors and license; third-party material is not relabeled as GPL-only. Upstream authors are also credited inside the shipped components, so the credit travels with every KDE Store archive: Plasma style metadata and `LICENSE.md`, Kvantum `AUTHORS` and `LICENSE.md`, the original `COPYING`/`COPYING-ICONS` files of the icons, and `metadata.json`/`LICENSE.md`/`LICENSE` inside each wallpaper directory. Full license texts are in [licenses/](licenses/) and in each release.

| Source | Used for | License and changes |
| --- | --- | --- |
| [Himprakash Deka — Utterly Nord Plasma](https://github.com/HimDek/Utterly-Nord-Plasma) | Kvantum artwork (`Xen.svg` / `.kvconfig`) | GPL-2.0-or-later (adapted under GPL-3.0-or-later); renamed and adapted palette, contrast, opacity and animation; added paired `XenDark` variant |
| [Himprakash Deka — Utterly Round Plasma Style](https://github.com/HimDek/Utterly-Round-Plasma-Style) | Plasma Style SVGs | GPL-2.0-or-later (adapted under GPL-3.0-or-later); renamed, repaired a duplicated tabbar SVG and adjusted surface colors and opacity |
| [KDE — Breeze Icons](https://invent.kde.org/frameworks/breeze-icons) | Complete light/dark icon collections | LGPL-3.0-or-later with upstream artwork clarification; recolored accents and neutral shades, renamed metadata and cleaned directory declarations |
| [Manjaro Breath artwork](https://gitlab.manjaro.org/artwork/themes/breath) | Bamboo and North wallpapers (optional) | CC-BY-SA-4.0 (https://creativecommons.org/licenses/by-sa/4.0/); redistributed unmodified with original author Andrey Koshelev and license notices retained |

Exact imported versions, the Utterly Round commit and icon-archive checksum are recorded in [sources.json](sources.json). Apart from the quick installer's download of this repository, no external theme downloads are needed during installation. Kvantum ([Tsu Jan — Kvantum](https://github.com/tsujan/Kvantum), GPL-3.0-or-later) is a separate runtime dependency and is not bundled. The optional `start-here-xen` launcher icon uses an Arch Linux-style silhouette; Arch Linux is a trademark of the Arch Linux project and no official endorsement is implied.

Implementation references: [KDE light/dark settings schema](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.7/kcms/lookandfeel/lookandfeelsettings.kcfg), [KDE Global Theme application](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.7/libklookandfeel/klookandfeelmanager.cpp), [Kvantum theme format](https://github.com/tsujan/Kvantum/blob/master/Kvantum/doc/Theme-Config), and [Plasma 6.7 light/dark toggle](https://kde.org/announcements/plasma/6/6.7.0/).
