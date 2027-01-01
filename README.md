# Xen Theme

**Xen KDE6 Global Theme** is a coordinated **Xen** (light) and **Xen Dark** theme family for KDE Plasma 6, maintained by **atalhatabak**. It features rounded surfaces, neutral charcoal and light colors with muted slate accents, translucent panels and Kvantum windows, matching splash and boot-splash themes, and native Plasma light/dark switching.

Project version: **1.2** ([changelog](CHANGELOG.md))<br>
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
| Icons | Xen | Xen Dark | `icons/Xen-Icons.tar.xz` (complete SVG collections, including the [`xen-logo`](icons/README.md#xen-logo) launcher icon) |
| Splash Screen | Xen | Xen Dark | `plasma/look-and-feel/*/contents/splash/` |
| Boot Splash Screen | Xen (optional, root) | Xen (shared) | `plymouth/xen/` |
| Login Screen | Xen wallpaper (optional, root) | Xen Dark wallpaper (optional, root) | `sddm/xen/` (SDDM) |
| Limine Boot Menu | Xen (optional, root) | Xen Dark (optional, root) | `limine/` |
| Application Style | Kvantum | Kvantum Dark | Paired Xen assets in `components/kvantum/Xen/` |
| Konsole appearance | Xen | Xen Dark | `konsole/` |
| Kate / KWrite syntax theme | Xen | Xen Dark | `kate/` |
| Yakuake Skin | Xen | Xen Dark | `yakuake/` |
| Desktop Layout (optional) | Xen | Xen Dark | `plasma/look-and-feel/*/contents/layouts/` |
| Modern Clock and Netspeed widgets (used by the Desktop Layout) | Shared | Shared | `plasma/plasmoids/` |
| Wallpaper | Xen North (default), North, Bamboo | Xen North Dark (default), North Dark, Bamboo Dark | `wallpapers/` |
| Third-party Extras (optional) | Obsidian, VS Code | Obsidian, VS Code | `extras/` ([setup guide](extras/README.md)) |
| Yakuake fullscreen fix (optional KWin script) | Shared | Shared | `extras/kwin/yakuake-fullscreen-fix/` ([what it does](#yakuake-fullscreen-fix)) |
| Sticky tile size (optional KWin script) | Shared | Shared | `extras/kwin/sticky-tile-size/` ([what it does](#sticky-tile-size)) |

Applying the Global Theme with default **Appearance** settings applies the Xen Light/Dark wallpaper (`Xen North`) and preserves your panels, widgets, desktop layout, titlebar button positions, pointers, system sounds, fonts, shortcuts and Konsole/Yakuake profiles.

If you also check **Desktop and window layout** in Global Theme settings, Xen applies its optional 33 px floating translucent bottom panel across connected screens (with launchers for the installed applications, a 2×2 virtual desktop pager, current-screen task manager and network speed widget), plus a top-left pie-chart system monitor (including CPU and GPU temperatures) and a top-centered white `Modern Clock` widget in every activity. The primary screen also gets two sticky notes on translucent dark cards in its bottom corners, if Plasma's Sticky Note widget (`kdeplasma-addons`) is installed; remove them if you do not use them. Applying the layout again replaces the desktop widgets, and Plasma moves the text of the old notes to the trash. If Syncthing Tray or Cachy-Update is installed, its icon stays in the popup of the system tray. Modern Clock and Netspeed Widget are required dependencies: `install.sh` installs the bundled copies, and KDE Store installs pull them through `X-KPackage-Dependencies`. If the system monitor is blank right after applying the layout on an older Plasma version, log out and back in or run `systemctl --user restart plasma-plasmashell` once.

---

## Installation

### Requirements

| | Needed for | If it is missing |
| --- | --- | --- |
| **KDE Plasma 6** | Everything | The installer stops |
| **Python 3.12+** | The installer | The installer stops |
| **Aurorae** | Title bars; part of most Plasma installations | The installer stops and shows the command to install it |
| **Kvantum** (Qt 6) | Translucent application windows | The installer stops and shows the command to install it, or use `--no-kvantum` |
| **Sticky Notes** widget, **ksystemstats** | Notes and system monitor on the desktop | The installer continues |
| [**Better Blur DX**](https://github.com/xarblu/kwin-effects-better-blur-dx) | Blur behind applications such as VS Code, Obsidian and Discord | KWin's own blur is used |

Plasma 6.6+ can switch between Xen and Xen Dark on a schedule, and 6.7+ has a quick toggle for it in Brightness & Color. In earlier versions select them yourself.

### Install

Run this in a terminal inside your Plasma session, as your normal user:

```sh
curl -fsSL https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/install.sh | sh
```

Or from a copy of the repository:

```sh
git clone --depth 1 https://github.com/atalhatabak/xen-kde-theme.git
cd xen-kde-theme
./install.sh
```

The installer first checks the requirements. If something is missing, it changes nothing and shows the command for your distribution. Then it asks what to install:

1. **Recommended:** everything in the table below that does not need root, with Xen Dark. This **replaces your panels and desktop widgets**.
2. **Choose each part:** light or dark, the desktop layout and each application.
3. **Only the files:** your desktop stays as it is. This is the default when Xen is already installed, so it is also how you update.

At the end it asks separately about the parts that need `sudo`, and only lists those your computer has.

| Part | What changes |
| --- | --- |
| Desktop | Global Theme, and the panel, system monitor, clock and sticky notes on every screen and in every activity |
| Blur | With Better Blur DX, adds VS Code, VSCodium, Obsidian, Discord and Claude to its list, with 85% opacity window rules, if they are installed. Your own list and rules are kept. Otherwise turns on KWin's own blur |
| Konsole, Yakuake | Xen profile and skin, the [Yakuake fullscreen fix](#yakuake-fullscreen-fix), and a window rule that shows Yakuake on every virtual desktop and activity. Without it, its shortcut on Wayland switches back to the desktop where you first opened it. Your own rule is kept |
| VS Code, Obsidian | Xen theme, in every known Obsidian vault |
| Lock screen | Xen wallpaper |
| NumLock | On at startup, if you have not chosen a setting |
| Login screen *(root)* | Xen look for Plasma Login Manager or SDDM, whichever is active |
| Boot splash *(root)* | Xen theme for Plymouth |
| Boot menu *(root)* | Xen look for Limine. The menu entries stay as they are |

Parts your computer does not have are skipped, and the summary says why. The previous panel layout, desktop notes and changed application files are copied to `~/.local/state/xen-theme/backups/`. Log out and back in when it finishes.

#### Options

```sh
./install.sh --full
curl -fsSL https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/install.sh | sh -s -- --full
```

| Option | Effect |
| --- | --- |
| `--full` | Everything in the table, without questions; only `sudo` asks for your password. The only mode that installs packages: Kvantum and the other missing requirements, and Better Blur DX on Arch-based distributions with `paru` or `yay` |
| `--yes` | The recommended setup, without questions and without `sudo` |
| `--system` | With `--yes`: also the parts that need root |
| `--update` | Only update the Xen files |
| `--light` | Use Xen (light) instead of Xen Dark |
| `--no-kvantum` | Install without Kvantum. If you install Kvantum later, apply the Global Theme once more |
| `--ref NAME` | With `curl`: install this tag or branch |
| `--prefix DIR` | Only copy the files to a folder, for packagers |

You can switch between **Xen** and **Xen Dark** at any time in **System Settings → Colors & Themes → Global Theme**.

### Optional: Login screen

The login screen appears before your session starts, so it has its own wallpaper. `--full` changes it for you; to change only this:

```sh
sudo python3 scripts/manage.py install-login                   # or: --variant light
sudo python3 scripts/manage.py uninstall-login                 # go back to the previous login screen
```

The script finds out which login manager is active:

- **Plasma Login Manager** (`plasmalogin`): the wallpaper is copied to `/usr/share/xen-theme/`, because the login screen cannot read your home directory, and set in `/etc/plasmalogin.conf`, the same file System Settings uses.
- **SDDM**: a theme named **Xen** is installed in `/usr/share/sddm/themes/xen/` and selected. It is KDE's own Breeze login screen with the Xen wallpaper, so it needs Breeze for SDDM (the package `sddm-theme-breeze` on Debian and Ubuntu). You can switch themes in System Settings → Login Screen (SDDM).

Other login managers, such as GDM, are not changed.

### Optional: Boot Splash Screen (Plymouth)

Plymouth themes live system-wide under `/usr/share/plymouth/themes/`, so installing the optional Xen boot splash requires root privileges:

```sh
sudo python3 scripts/manage.py install-plymouth
```

Then select **Xen** in **System Settings → Colors & Themes → Boot Splash Screen**, or pass `--apply-plymouth` to also run `plymouth-set-default-theme -R xen`. Remove it later with `sudo python3 scripts/manage.py uninstall-plymouth`.

The boot splash and the login splash show the same Xen symbol at the same place, with light running over it, so starting the computer looks like one continuous animation. The login splash is part of the Global Theme and needs no extra step; to preview it, run `ksplashqml --test org.xen.dark.desktop` (click to close).

### Optional: Boot menu (Limine)

![Limine boot menu with the Xen Dark look](docs/previews/XenDarkBootMenu.png)

`--full` also changes the look of the [Limine](https://limine-bootloader.org/) boot menu. To change only this:

```sh
sudo python3 scripts/manage.py install-limine                  # or: --variant light
sudo python3 scripts/manage.py uninstall-limine                # go back to the previous look
```

This copies the wallpaper to the boot partition and sets only the wallpaper, branding and color options at the top of `limine.conf`. Menu entries, snapshots, the timeout and the default entry are not changed. If a checksum of `limine.conf` is enrolled in Limine, the script stops without changing anything, because Limine would then refuse to start. To set the options yourself, copy them from `limine/xen-dark.conf` or `limine/xen-light.conf`.

---

## Kvantum & Blur Setup

Xen uses **Kvantum** to render translucent, frosted-glass Qt application windows (Dolphin, System Settings, KWrite, etc.) paired with KWin's **Blur** effect. The application-style engine is named **Kvantum** in KDE; **Xen** is the theme selected inside Kvantum.

### 1. Install the Qt 6 Kvantum engine

Install it from your distribution's repositories:

| Distribution | Command |
| --- | --- |
| **Arch / CachyOS / EndeavourOS** | `sudo pacman -S kvantum` *(optional Qt 5: `kvantum-qt5`)* |
| **Debian / Ubuntu / KDE neon** | `sudo apt install qt-style-kvantum` *(`qt6-style-kvantum` in older releases)* |
| **Fedora** | `sudo dnf install kvantum` |
| **openSUSE** | `sudo zypper install kvantum-qt6` *(optional Qt 5: `kvantum-qt5`)* |

### 2. Install and select the Xen Kvantum theme

- **With `install.sh`:** Done automatically — the installer copies `components/kvantum/Xen/` to `~/.config/Kvantum/Xen/` and sets `theme=Xen` in `~/.config/Kvantum/kvantum.kvconfig`.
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

Companion themes matching Xen's exact Light and Dark palettes live in [`extras/`](extras/README.md). They are optional. The installer adds them in the recommended setup if it finds the applications, and asks about each one if you choose the parts yourself.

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
     - *Recommended, and what the installer uses:* select **Blur only matching** and add the window class of each app on its own line, such as `md.obsidian.Obsidian` (or `obsidian`) and `com.microsoft.VSCode` (or `code`). KDE applications such as Dolphin ask for blur themselves and need no entry.
     - *Everything:* select **Blur all except matching** and leave the class list empty. All translucent windows are blurred.
   - *(Note: third-party KWin C++ plugins must be rebuilt whenever KWin/Plasma receives a minor/major upgrade.)*
3. **Enable window translucency in the apps:**
   - **Obsidian:** turn on **Settings → Appearance → Translucent window** (keeps text 100% sharp; optionally fine-tune with a KWin Window Rule opacity around `80–85%`).
   - **VS Code:** open **System Settings → Window Management → Window Rules → Add New…**, match Window Class `code` (or `com.microsoft.VSCode`), and add **Active opacity** / **Inactive opacity** set to **Force** at `~85–90%`.

### Yakuake fullscreen fix

On Wayland, Yakuake has a bug that is not related to Xen. If you hide Yakuake while it is full screen, open it again and then leave full screen, the terminal returns to half height but its window does not: an empty black or blurred area stays below the terminal.

`extras/kwin/yakuake-fullscreen-fix/` is a small KWin script that remembers Yakuake's normal size and restores it when you leave full screen. It does not modify Yakuake, so updates do not remove it. The installer enables it together with the Xen look for Yakuake; to install only this script:

```sh
kpackagetool6 --type KWin/Script --install extras/kwin/yakuake-fullscreen-fix
kwriteconfig6 --file kwinrc --group Plugins --key yakuake-fullscreen-fixEnabled true
qdbus6 org.kde.KWin /KWin reconfigure
```

See [extras/README.md](extras/README.md) for additional details and packaging notes.

### Sticky tile size

KWin keeps tiles separately for each virtual desktop. If you tile a window that is shown on all desktops, it is tiled only on the desktop where you did it, and goes back to its old size on the others.

`extras/kwin/sticky-tile-size/` is a small KWin script that keeps such a window at the same size and position on every desktop. It is not related to Xen, and the installer does not install it:

```sh
kpackagetool6 --type KWin/Script --install extras/kwin/sticky-tile-size
kwriteconfig6 --file kwinrc --group Plugins --key sticky-tile-sizeEnabled true
qdbus6 org.kde.KWin /KWin reconfigure
```

See [extras/README.md](extras/README.md#sticky-tile-size-kwin-script) for its limits and how to remove it.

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
| `dist/Xen-1.2.tar.xz` | Complete offline bundle: both variants, every component, installers and licenses | Additional file on the Global Theme pages; GitHub release |
| `dist/Xen-GlobalTheme.tar.xz`, `dist/XenDark-GlobalTheme.tar.xz` | Global Theme (look-and-feel + Splash Screen) packages | Global Themes (Plasma 6) |
| `dist/Xen-PlasmaStyle.tar.xz`, `dist/XenDark-PlasmaStyle.tar.xz` | Plasma style packages | Plasma Themes |
| `dist/Xen-Aurorae.tar.xz` | Both window decorations | Aurorae Themes |
| `dist/Xen-ColorSchemes.tar.xz` | Both color schemes | Color Schemes |
| `dist/Xen-Icons.tar.xz` | Both icon themes | Icons |
| `dist/Xen-Kvantum.tar.xz` | Paired Xen and XenDark Kvantum artwork | Kvantum |
| `dist/Xen-Wallpaper.tar.xz` | Xen North wallpaper, light and dark | KDE Wallpaper (other) |
| `dist/Xen-Plymouth.tar.xz` | Xen boot splash theme | Plymouth Themes |
| `dist/Xen-Konsole.tar.xz` | Both Konsole color schemes | Konsole Color Schemes |
| `dist/Xen-Kate.tar.xz` | Both Kate / KWrite syntax themes | KSyntaxHighlighting Themes |
| `dist/Xen-Yakuake.tar.xz` | Both Yakuake skins | Yakuake Skins |
| `dist/SHA256SUMS` | Release checksums | — |

Each archive matches the format of the corresponding System Settings **Get New…** installer, so every component can be published and installed separately. Both Global Theme packages declare `X-KPackage-Dependencies` (`kns://...`) for the matching Plasma Style, Color Schemes, Aurorae window decorations, Icon Theme, Xen North wallpaper, `Modern Clock` and `Netspeed Widget` so KDE Store installs pull them automatically. Kvantum and Plymouth still require separate installation (or the quick installer / complete bundle). The North and Bamboo wallpapers are included only in the complete bundle.

After uploading to the KDE Store, run `python3 scripts/update-store.py` and commit `store.json` before tagging the release. `install.sh` uses the versions and dates in that file to mark its components as installed in the **Get New…** windows; with outdated values, Plasma offers an update that is already installed.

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

`--prefix` stages data in `PREFIX/share` and Kvantum artwork in `PREFIX/config`; it does not check the requirements. It never applies the theme or registers it in your session.

`make check` validates component references, metadata and author credits, previews, all SVG sources, bundled icon links, normal-text palette contrast and license files.

## Updating and removing

To update, run the installer again and press Enter, or use `--update`. Then close and reopen System Settings, then switch to the other Xen Global Theme and back. Restart Dolphin and other open Qt applications to recreate translucent surfaces with the new opacity. The existing light/dark pairing remains registered.

Re-run the installer after pulling changes. Changed pre-existing Xen components are backed up under `$XDG_DATA_HOME/xen-theme/backups/` (normally `~/.local/share/xen-theme/backups/`). Identical components are left alone. If you already have Modern Clock or Netspeed Widget, the installer keeps yours.

Before removing Xen, select another Global Theme and another application style or Kvantum family. Then:

```sh
python3 ~/.local/share/xen-theme/manage.py restore-settings
python3 ~/.local/share/xen-theme/manage.py uninstall
```

If you changed the login screen, boot splash or boot menu, undo that **before** the last command:

```sh
sudo python3 ~/.local/share/xen-theme/manage.py uninstall-login
sudo python3 ~/.local/share/xen-theme/manage.py uninstall-plymouth
sudo python3 ~/.local/share/xen-theme/manage.py uninstall-limine
```

The installer keeps this copy of `manage.py` so removal works without a checkout; `python3 scripts/manage.py` works the same way from a checkout.

The setup step also turns NumLock on at Plasma startup, but only if you have not chosen a NumLock setting yourself (System Settings → Keyboard). It does not affect the login screen.

Configuration restoration only restores keys that still have the values written by Xen; subsequent personal changes are preserved. Uninstallation removes only components whose contents still match the installation manifest. Edited components and backups are kept. The VS Code and Obsidian theme choice, the window rules named "Xen: translucent …" and installed packages stay until you change them. Konsole profiles or a wallpaper that you selected manually should also be changed manually.

XDG data, configuration and state directories are respected. The installer writes only Xen component roots; it does not replace `kdeglobals`, `kwinrc`, the existing Kvantum configuration, or other themes wholesale.

## Credits and attribution

Xen is created and maintained by **atalhatabak**. Xen's original code, metadata, color schemes, Konsole schemes, Kate syntax themes, Yakuake skins, Aurorae window decorations, Plasma splash screens, desktop layout script, Plymouth boot splash theme, Limine boot menu options, Xen logo, Obsidian & VS Code companion themes and modifications are **GPL-3.0-or-later**. Each bundled third-party work keeps its original authors and license; third-party material is not relabeled as GPL-only. Upstream authors are also credited inside the shipped components, so the credit travels with every KDE Store archive: Plasma style metadata and `LICENSE.md`, Kvantum `AUTHORS` and `LICENSE.md`, the original `COPYING`/`COPYING-ICONS` files of the icons, and `metadata.json`/`LICENSE.md`/`LICENSE` inside each wallpaper directory. The splash backdrops and Limine wallpapers are blurred adaptations of Xen North and stay under CC-BY-SA-4.0. Full license texts are in [licenses/](licenses/) and in each release.

| Source | Used for | License and changes |
| --- | --- | --- |
| [Himprakash Deka — Utterly Nord Plasma](https://github.com/HimDek/Utterly-Nord-Plasma) | Kvantum artwork (`Xen.svg` / `.kvconfig`) | GPL-2.0-or-later (adapted under GPL-3.0-or-later); renamed and adapted palette, contrast, opacity and animation; added paired `XenDark` variant |
| [Himprakash Deka — Utterly Round Plasma Style](https://github.com/HimDek/Utterly-Round-Plasma-Style) | Plasma Style SVGs | GPL-2.0-or-later (adapted under GPL-3.0-or-later); renamed, repaired a duplicated tabbar SVG and adjusted surface colors and opacity |
| [KDE — Breeze Icons](https://invent.kde.org/frameworks/breeze-icons) | Complete light/dark icon collections | LGPL-3.0-or-later with upstream artwork clarification; recolored accents and neutral shades, renamed metadata and cleaned directory declarations |
| [Manjaro Breath artwork](https://gitlab.manjaro.org/artwork/themes/breath) | Xen North (default), North and Bamboo wallpapers | CC-BY-SA-4.0 (https://creativecommons.org/licenses/by-sa/4.0/); original author Andrey Koshelev. North and Bamboo were converted to JPEG and are otherwise unmodified. Xen North is a version of North edited by atalhatabak with Google Gemini, under the same license |
| [Prayag Jain — Modern Clock](https://github.com/prayag2/kde_modernclock) | Desktop clock widget | GPL-3.0; redistributed unmodified with its bundled Anurati and Poppins (OFL-1.1) fonts |
| [Daniel Faust — Netspeed Widget](https://github.com/dfaust/plasma-applet-netspeed-widget) | Panel network speed widget | GPL-2.0-or-later; redistributed unmodified |

Exact imported versions, the Utterly Round commit and icon-archive checksum are recorded in [sources.json](sources.json). Apart from the quick installer's download of this repository, no external theme downloads are needed during installation. Kvantum ([Tsu Jan — Kvantum](https://github.com/tsujan/Kvantum), GPL-3.0-or-later) is a separate runtime dependency and is not bundled.

Implementation references: [KDE light/dark settings schema](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.7/kcms/lookandfeel/lookandfeelsettings.kcfg), [KDE Global Theme application](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.7/libklookandfeel/klookandfeelmanager.cpp), [Kvantum theme format](https://github.com/tsujan/Kvantum/blob/master/Kvantum/doc/Theme-Config), and [Plasma 6.7 light/dark toggle](https://kde.org/announcements/plasma/6/6.7.0/).
