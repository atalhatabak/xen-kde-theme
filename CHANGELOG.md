# Changelog

## Unreleased

### Added
- Sticky tile size, an optional KWin script that keeps a tiled window on all desktops at the same size on every virtual desktop. The installer does not install it. See `extras/README.md`.

## 1.2 — 2027-01-01

### Added
- One installer, `install.sh`, also for use with `curl`. It checks the requirements, shows the command for what is missing and asks what to install. See `./install.sh --help`.
- Install without Kvantum with `--no-kvantum`.
- With Better Blur DX, window rules for VSCodium, Discord and Claude, next to VS Code and Obsidian.
- A window rule that opens Yakuake on the current virtual desktop and activity on Wayland.
- Xen look for the SDDM login screen, used by Kubuntu and others (optional). The installer sets it up where SDDM is active.
- The desktop layout adds two sticky notes, one in each bottom corner of the primary screen, with a short starting text. Remove them if you do not use them.

### Changed
- New default wallpaper, Xen North, for the desktop, lock screen, login screen, splash screen and Limine boot menu. The Global Themes in the KDE Store now bring it along. North and Bamboo remain available.
- `quick-install.sh` now runs `install.sh`. The options `--apply` and `--configure` of `install.sh` are gone; use `--yes` or `--update`.
- Only `--full` installs packages. It no longer asks before it starts.
- The download for `curl` no longer contains the screenshots.
- The North and Bamboo wallpapers are JPEG files, 7 MB instead of 50 MB.
- Better Blur DX only blurs the applications on its list and those that ask for blur. If you chose to blur everything except the list, that stays.
- The desktop clock is white in both themes, so it stays readable after a light/dark switch.
- The transparent sticky note with light text has a translucent dark card.
- Desktop widgets with a box, such as the system monitor, blur the wallpaper behind them.

### Fixed
- Setting up Better Blur DX reversed the meaning of an existing application list.
- Removing Xen with the installed `manage.py` stopped with an error.
- The system monitor on the desktop was empty until Plasma restarted after applying the desktop layout.
- The clock and the system monitor overlapped on screens narrower than 1472 px.
- Task manager icons were tiny on a panel at the top of the screen ([#1](https://github.com/atalhatabak/xen-kde-theme/issues/1)).

## 1.1 — 2026-12-23

### Added
- `./install.sh --full` sets up the whole desktop with one command and skips what your computer does not have.
- Network speed widget on the panel, and CPU and GPU temperatures in the system monitor.
- Xen look for the Plasma Login Manager screen and the Limine boot menu (optional).
- KWin script for a Yakuake bug that left an empty area after full screen (optional).
- NumLock is turned on at startup if you have not chosen a setting.

### Changed
- New Xen logo as the application launcher icon, sharp at every size.
- New animated boot splash and login splash.
- Modern Clock and Netspeed Widget are now required and installed automatically.
- Syncthing Tray and Cachy-Update stay in the system tray popup.

### Fixed
- The clock and the system monitor appear on every screen and in every activity.
- A clean install showed the default clock instead of Modern Clock.
- The panel only shows launchers for installed applications.
- Parts installed with `install.sh` now appear as installed in the KDE Store windows.
- Windows are no longer blurred twice with Better Blur DX.

Only the Global Themes, Icons and boot splash changed in the KDE Store. All other parts remain at 1.0.

## 1.0 — 2026-12-06

- First release.
