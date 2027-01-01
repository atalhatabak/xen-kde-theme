#!/bin/sh
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Install Xen and Xen Dark for the current user from this directory.
set -eu

usage() {
    cat <<'EOF'
Xen KDE Plasma 6 Global Theme Installer

Usage:
  ./install.sh [options]

What it installs (for the current user, no root required):
  - Global Themes & Splash Screens (Xen, Xen Dark) + optional Desktop Layout
  - Color Schemes, Plasma Styles, Aurorae Window Decorations, Icon Themes
  - Paired Kvantum Light/Dark Theme, Konsole, Kate/KWrite, Yakuake, Wallpapers
  - Registers native Light/Dark switching, selects Kvantum family, enables KWin Blur

Options:
  --full[=dark|light]     Set up everything on this computer (default: dark):
                          Kvantum, all themes, the desktop layout, Konsole,
                          Yakuake, lock screen, login screen, boot splash,
                          Limine boot menu, VS Code and Obsidian. Replaces your panels and
                          desktop widgets, and asks for your sudo password.
  --yes                   With --full, do not ask for confirmation
  --apply                 Apply Xen or Xen Dark matching your current appearance
  --apply=light           Apply Xen (Light) immediately
  --apply=dark            Apply Xen Dark immediately
  --prefix DIR            Stage files under DIR/share and DIR/config without
                          touching desktop settings (cannot be combined with --apply)
  -h, --help              Show this help message and exit

Examples:
  ./install.sh --full               Install and apply everything (Xen Dark)
  ./install.sh                      Install & register defaults (keep current theme)
  ./install.sh --apply              Install & apply Xen or Xen Dark automatically
  ./install.sh --apply=dark         Install & switch to Xen Dark
  ./install.sh --prefix /tmp/xen    Dry-run / stage files in a temporary directory

Optional components & maintenance (via scripts/manage.py):
  sudo python3 scripts/manage.py install-plymouth
      Install the Xen Plymouth boot splash in /usr/share/plymouth/themes/xen
      (add --apply-plymouth to also set default & rebuild initramfs)

  python3 scripts/manage.py restore-settings
  python3 scripts/manage.py uninstall
      Restore Xen-managed settings and remove unmodified installed files

  sudo python3 scripts/manage.py install-login
      Use the Xen wallpaper on the login screen (Plasma Login Manager or SDDM)
      (undo with uninstall-login)

  sudo python3 scripts/manage.py install-limine
      Give the Limine boot menu the Xen look without changing its entries
      (undo with uninstall-limine)

  See extras/README.md for optional Obsidian and VS Code themes and the
  Yakuake fullscreen fix (KWin script).
EOF
}

# A normal desktop install includes Xen's KDE integration defaults. Prefix
# installs are staging operations and must remain isolated from the session.
configure=--configure
for argument in "$@"; do
    case "$argument" in
        --full|--full=*) exec python3 "$(dirname "$0")/scripts/full_setup.py" "$@" ;;
        -h|--help) usage; exit 0 ;;
        --prefix|--prefix=*) configure= ;;
        --configure) configure= ;;
    esac
done

if [ -n "$configure" ]; then
    exec python3 "$(dirname "$0")/scripts/manage.py" install "$@" "$configure"
fi
exec python3 "$(dirname "$0")/scripts/manage.py" install "$@"
