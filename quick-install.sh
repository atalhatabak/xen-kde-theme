#!/bin/sh
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Kept for links to the old quick installer. It runs install.sh, which replaced it.

main() {
    set -eu
    url=https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/install.sh
    script=$(curl -fsSL "$url" || wget -qO- "$url") || { echo "Error: Could not download $url" >&2; exit 1; }
    for option in "$@"; do
        shift
        case $option in
            --no-apply) option=--update ;;
            --no-deps) option=--no-kvantum ;;
        esac
        set -- "$@" "$option"
    done
    sh -c "$script" xen-install "$@"
}

main "$@"
