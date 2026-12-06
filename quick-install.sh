#!/bin/sh
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Xen quick installer: downloads Xen, installs the Kvantum engine if it is
# missing, then installs, configures and applies the Xen Global Theme.
#
#   curl -fsSL https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/quick-install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/quick-install.sh | sh -s -- --dark
#
# Everything runs inside main(), so a partially downloaded script does nothing.

REPO="atalhatabak/xen-kde-theme"

usage() {
    cat <<'EOF'
Usage: quick-install.sh [options]

  --light       Apply Xen (light)
  --dark        Apply Xen Dark
                Default: follow the current light or dark appearance
  --no-apply    Install and configure without switching the Global Theme
  --no-deps     Do not install Kvantum with the system package manager
  --ref REF     Install a tag or branch, for example v1.0 (default: latest default branch)
  -h, --help    Show this help
EOF
}

say() { printf '%s\n' "$*"; }
die() { printf 'Error: %s\n' "$*" >&2; exit 1; }
has() { command -v "$1" >/dev/null 2>&1; }

have_kvantum() {
    old_ifs=$IFS
    IFS=:
    for dir in ${QT_PLUGIN_PATH:-}; do
        if [ -e "$dir/styles/libkvantum.so" ]; then IFS=$old_ifs; return 0; fi
    done
    IFS=$old_ifs
    for plugin in /usr/lib/qt6/plugins/styles/libkvantum.so /usr/lib64/qt6/plugins/styles/libkvantum.so \
                  /usr/lib/*/qt6/plugins/styles/libkvantum.so /usr/local/lib/qt6/plugins/styles/libkvantum.so; do
        [ -e "$plugin" ] && return 0
    done
    return 1
}

install_kvantum() {
    if has pacman; then set -- pacman -S --needed kvantum
    elif has apt-get; then set -- apt-get install qt6-style-kvantum
    elif has dnf; then set -- dnf install kvantum
    elif has zypper; then set -- zypper install kvantum-qt6
    else return 1
    fi
    # The script itself may arrive on stdin, so prompts must read the terminal.
    (: </dev/tty) 2>/dev/null || return 1
    say "Kvantum (Qt style engine) is missing. Installing it with: sudo $*"
    sudo "$@" </dev/tty
}

download() {
    if has curl; then curl -fL --progress-bar -o "$2" "$1"
    elif has wget; then wget -O "$2" "$1"
    else die "curl or wget is required."
    fi
}

main() {
    set -eu
    variant=auto apply=1 deps=1 ref=HEAD
    while [ $# -gt 0 ]; do
        case $1 in
            --light) variant=light ;;
            --dark) variant=dark ;;
            --no-apply) apply=0 ;;
            --no-deps) deps=0 ;;
            --ref) [ $# -ge 2 ] || die "--ref needs a tag or branch."; ref=$2; shift ;;
            --ref=*) ref=${1#--ref=} ;;
            -h|--help) usage; exit 0 ;;
            *) usage >&2; die "Unknown option: $1" ;;
        esac
        shift
    done

    [ "$(id -u)" -ne 0 ] || die "Run this as your normal desktop user, not as root."
    has python3 && python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' \
        || die "Python 3.12 or later is required."
    has kwriteconfig6 && has kreadconfig6 || die "KDE Plasma 6 is required (kwriteconfig6 was not found)."
    has tar || die "tar is required."

    if ! have_kvantum; then
        if [ "$deps" = 1 ] && install_kvantum && have_kvantum; then
            say "Kvantum installed."
        else
            say "Warning: Kvantum was not installed. Xen will fall back to another application style."
            say "Install it with your package manager (kvantum, qt6-style-kvantum or kvantum-qt6) and re-run."
        fi
    fi

    tmp=$(mktemp -d "${TMPDIR:-/tmp}/xen-install.XXXXXX")
    trap 'rm -rf "$tmp"' EXIT
    trap 'exit 1' INT TERM
    url="https://github.com/$REPO/archive/$ref.tar.gz"
    say "Downloading Xen from $url"
    download "$url" "$tmp/xen.tar.gz" || die "Download failed: $url"
    mkdir "$tmp/src"
    tar -xzf "$tmp/xen.tar.gz" -C "$tmp/src" --strip-components=1
    [ -f "$tmp/src/scripts/manage.py" ] || die "The downloaded archive does not contain Xen."

    set --
    [ "$apply" = 1 ] && set -- "--apply=$variant"
    sh "$tmp/src/install.sh" "$@"
    tool="${XDG_DATA_HOME:-$HOME/.local/share}/xen-theme/manage.py"
    say ""
    say "Xen is installed. To remove it later, select another Global Theme first, then run:"
    say "  python3 '$tool' restore-settings"
    say "  python3 '$tool' uninstall"
}

main "$@"
