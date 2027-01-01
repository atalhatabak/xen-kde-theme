# Xen Extras (Third-Party App Themes and Fixes)

Optional companion themes that match the **Xen** (light) and **Xen Dark** KDE Plasma 6 palette. The recommended setup of `./install.sh` adds them if it finds the applications. To leave an application untouched, choose the parts yourself or use `./install.sh --update`.

---

## Obsidian (Full Community Theme)

`extras/obsidian/Xen/` is a complete Obsidian theme (`manifest.json` + `theme.css`) supporting both **Light** and **Dark** modes as well as Obsidian's built-in translucent window mode.

### Local install

Copy the `Xen` folder into your vault's `.obsidian/themes/` directory:

```sh
mkdir -p "/path/to/YourVault/.obsidian/themes"
cp -r extras/obsidian/Xen "/path/to/YourVault/.obsidian/themes/"
```

Then in Obsidian:
1. Open **Settings → Appearance → Themes** and select **Xen**.
2. *(Optional blur/translucency)* Enable **Settings → Appearance → Translucent window**. Combined with a KWin force-blur effect (e.g. `kwin-effects-better-blur-dx`), Obsidian's background becomes frosted glass while text remains 100% crisp.

### Publishing to Obsidian Community Themes (later)

Because `extras/obsidian/Xen/` already follows Obsidian's official theme format (`manifest.json` + `theme.css`), you can publish it to Obsidian's built-in theme browser later by hosting `manifest.json` and `theme.css` at the root of a GitHub repository (or dedicated release repo) and opening a pull request to [`obsidianmd/obsidian-releases`](https://github.com/obsidianmd/obsidian-releases) adding an entry to `community-css-themes.json`.

---

## Visual Studio Code

`extras/vscode/xen-theme/` contains the source extension for **Xen Light** and **Xen Dark**, and `extras/vscode/xen-theme-1.0.0.vsix` is the ready-to-install VSIX package (regenerate with `python3 scripts/build-vscode-vsix.py`).

### Local install (recommended)

Modern VS Code only lists extensions registered in `extensions.json`, so install via the bundled `.vsix`:

```sh
code --install-extension extras/vscode/xen-theme-1.0.0.vsix
```

*(For VSCodium, run `codium --install-extension extras/vscode/xen-theme-1.0.0.vsix`.)*

Then open the Command Palette (`Ctrl+Shift+P`) → **Preferences: Color Theme** → choose **Xen Dark** or **Xen Light**.

---

## Yakuake Fullscreen Fix (KWin script, Wayland)

`extras/kwin/yakuake-fullscreen-fix/` works around a Yakuake bug that is not related to Xen: if you hide Yakuake while it is full screen, show it again and then leave full screen, the terminal shrinks but the window stays full height, with an empty (black or blurred) area below it. The script remembers Yakuake's normal size and restores it. See [KDE bug 458293](https://bugs.kde.org/show_bug.cgi?id=458293) for a closely related report.

It relies on Yakuake's option to remember full screen mode (`RememberFullscreen=true` in `~/.config/yakuakerc`) being on.

### Install

```sh
kpackagetool6 --type KWin/Script --install extras/kwin/yakuake-fullscreen-fix
kwriteconfig6 --file kwinrc --group Plugins --key yakuake-fullscreen-fixEnabled true
qdbus6 org.kde.KWin /KWin reconfigure
```

If the empty area is already visible, quit and restart Yakuake once.

### Remove

```sh
kwriteconfig6 --file kwinrc --group Plugins --key yakuake-fullscreen-fixEnabled --delete
kpackagetool6 --type KWin/Script --remove yakuake-fullscreen-fix
qdbus6 org.kde.KWin /KWin reconfigure
```

---

## Sticky Tile Size (KWin script)

`extras/kwin/sticky-tile-size/` keeps a tiled window that is shown on all desktops at the same size and position on every virtual desktop. Without it, KWin tiles the window only on the desktop where you tiled it, and gives it its old size on the others. It is not related to Xen, and `./install.sh` does not install it. Tested with KWin 6.8.4.

- The last place wins: if you move or tile the window on one desktop, it stays there on all of them.
- Windows that are on a single desktop are not changed.
- After you switch desktops and come back, a window that you take out of its tile may keep the size of the tile instead of its size before tiling.

### Install

```sh
kpackagetool6 --type KWin/Script --install extras/kwin/sticky-tile-size
kwriteconfig6 --file kwinrc --group Plugins --key sticky-tile-sizeEnabled true
qdbus6 org.kde.KWin /KWin reconfigure
```

### Remove

```sh
kwriteconfig6 --file kwinrc --group Plugins --key sticky-tile-sizeEnabled --delete
kpackagetool6 --type KWin/Script --remove sticky-tile-size
qdbus6 org.kde.KWin /KWin reconfigure
```

---

## Optional: Frosted-Glass Blur on Electron Apps (Wayland)

Electron/Chromium apps (Obsidian, VS Code, etc.) do not natively request KWin background blur, so KDE's built-in **Blur** effect will not blur them on its own. If you want translucent blurred backgrounds behind them under KDE Plasma 6:

1. Install a third-party KWin force-blur effect such as [**`kwin-effects-better-blur-dx`**](https://github.com/xarblu/kwin-effects-better-blur-dx) (e.g. via AUR on Arch/CachyOS or Copr on Fedora).
2. Open **System Settings → Window Management → Desktop Effects**:
   - **Disable** KDE's built-in **Blur** (running both blur effects together causes rendering conflicts / double-blur).
   - **Enable** **Better Blur DX** and configure its **Force blur** tab:
     - *Recommended:* choose **Blur only matching** and add the window class of each app on its own line, such as `md.obsidian.Obsidian` (or `obsidian`) and `com.microsoft.VSCode` (or `code`). KDE applications such as Dolphin ask for blur themselves and need no entry.
     - *Everything:* choose **Blur all except matching** with an empty class list. All translucent windows are blurred.
   - *(Note: third-party KWin plugins must be rebuilt whenever KWin/Plasma is updated.)*
3. Enable transparency in the apps:
   - **Obsidian:** turn on **Settings → Appearance → Translucent window** (text stays 100% opaque; optionally pair with a KWin Window Rule opacity around `80–85%`).
   - **VS Code:** add a KWin Window Rule (**System Settings → Window Management → Window Rules → Add New…**) matching window class `code` (or `com.microsoft.VSCode`) and force **Active opacity** / **Inactive opacity** to `~85–90%`.
