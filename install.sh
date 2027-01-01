#!/bin/sh
# SPDX-FileCopyrightText: 2026 atalhatabak
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Check what Xen needs, ask what to install and install it.
#
#   ./install.sh
#   curl -fsSL https://raw.githubusercontent.com/atalhatabak/xen-kde-theme/HEAD/install.sh | sh
#
# In a copy of the repository it uses the files next to it. Run with curl, it downloads
# them first. Everything runs inside main(), so a partially downloaded script does nothing.

REPO="atalhatabak/xen-kde-theme"
RAW="https://raw.githubusercontent.com/$REPO/HEAD/install.sh"

usage() {
    cat <<EOF
Xen and Xen Dark for KDE Plasma 6

Usage: ./install.sh [options]
       curl -fsSL $RAW | sh -s -- [options]

  (no options)     Check requirements, then ask what to install
  --full           Everything, no questions: packages, desktop, login screen,
                   boot splash and boot menu. Parts this computer does not
                   have are skipped
  --yes            Recommended setup, no questions, no sudo
  --system         With --yes: also login screen, boot splash and boot menu
  --update         Only update the Xen files, keep your desktop as it is
  --light          Use Xen (light) instead of Xen Dark
  --no-kvantum     Install without Kvantum
  --ref NAME       With curl: use this tag or branch
  --prefix DIR     Only copy the files to DIR (for packagers)
  -h, --help       Show this help

--full, --yes and the recommended setup replace your panels and desktop widgets.
The old ones are saved in ~/.local/state/xen-theme/backups.

Remove Xen (select another Global Theme first):
  python3 ~/.local/share/xen-theme/manage.py restore-settings
  python3 ~/.local/share/xen-theme/manage.py uninstall
EOF
}

say() { printf '%s\n' "$*"; }
die() { printf 'Error: %s\n' "$*" >&2; exit 1; }
has() { command -v "$1" >/dev/null 2>&1; }
has_terminal() { [ -t 0 ] || (: </dev/tty) 2>/dev/null; }

# Look for a Qt 6 plugin in the usual folders. The name may contain wildcards.
has_plugin() {
    plugin=$1
    old_ifs=$IFS
    IFS=:
    set -- ${QT_PLUGIN_PATH:-}
    IFS=$old_ifs
    for plugins in "$@" /usr/lib/qt6/plugins /usr/lib64/qt6/plugins /usr/lib/*-linux-gnu/qt6/plugins \
                   /usr/local/lib/qt6/plugins /usr/local/lib64/qt6/plugins; do
        for file in "$plugins"/$plugin; do
            [ -e "$file" ] && return 0
        done
    done
    return 1
}

has_kvantum() { has_plugin styles/libkvantum.so; }
has_aurorae() { has_plugin 'org.kde.kdecoration*/org.kde.kwin.aurorae*.so'; }
has_notes() { has_plugin plasma/applets/org.kde.plasma.notes.so || [ -d /usr/share/plasma/plasmoids/org.kde.plasma.notes ]; }
has_sensors() { has ksystemstats || [ -e /usr/libexec/ksystemstats ]; }

# Print the version of Plasma. Its session files contain it. Starting plasmashell loads the whole
# shell, which fails on some computers, so that is only the second choice.
plasma_version() {
    for file in /usr/share/wayland-sessions/plasma.desktop /usr/share/xsessions/plasmax11.desktop; do
        version=$(sed -n 's/^X-KDE-PluginInfo-Version=//p' "$file" 2>/dev/null) || :
        if [ -n "$version" ]; then say "$version"; return; fi
    done
    QT_QPA_PLATFORM=offscreen plasmashell --version 2>/dev/null | sed 's/.* //'
}

# Set $install to the command that installs packages here, and $unattended to its options.
find_package_manager() {
    install='' unattended=''
    if [ -e /run/ostree-booted ] && has rpm-ostree; then install="rpm-ostree install"
    elif has pacman; then install="pacman -S --needed" unattended="--noconfirm"
    elif has apt-get; then install="apt install" unattended="-y"
    elif has dnf; then install="dnf install" unattended="-y"
    elif has zypper; then install="zypper install" unattended="-y"
    fi
}

# Print the package of a part, or nothing if its name is not known here.
package_of() {
    case "$install:$1" in
        :*) ;;
        apt*:kvantum)
            # Debian renamed it. Use the old name only where the new one does not exist yet.
            if ! apt-cache show qt-style-kvantum >/dev/null 2>&1 && apt-cache show qt6-style-kvantum >/dev/null 2>&1
            then say qt6-style-kvantum
            else say qt-style-kvantum
            fi ;;
        apt*:aurorae) say kwin-style-aurorae ;;
        apt*:notes) say plasma-widgets-addons ;;
        zypper*:kvantum) say kvantum-qt6 ;;
        zypper*:aurorae) say aurorae6 ;;
        zypper*:notes) ;;
        *:notes) say kdeplasma-addons ;;
        *:sensors) say ksystemstats ;;
        *) say "$1" ;;
    esac
}

# Report one part and add it to the lists if it is missing.
check_part() {
    if "has_$1"; then
        say "  ✓ $2"
        return
    fi
    say "  ✗ $2"
    package=$(package_of "$1")
    case $1 in
        kvantum) missing=Kvantum required="$required${package:+ $package}" ;;
        aurorae) missing="$missing${missing:+ and }Aurorae" required="$required${package:+ $package}" ;;
        *) optional="$optional${package:+ $package}" ;;
    esac
}

check_parts() {
    missing='' required='' optional=''
    if [ "$kvantum" = 1 ]; then check_part kvantum "Kvantum (application windows)"
    else say "  - Kvantum (not used)"
    fi
    check_part aurorae "Aurorae (title bars)"
    check_part notes "Sticky Notes widget (optional)"
    check_part sensors "System monitor data (optional)"
}

# Stop if something required is missing. Only --full installs packages.
check_requirements() {
    say "Checking this computer"
    has plasmashell || die "Xen needs KDE Plasma 6; found no Plasma. Nothing was changed."
    plasma=$(plasma_version)
    case $plasma in
        6.*) say "  ✓ KDE Plasma $plasma" ;;
        '') say "  ? KDE Plasma (could not read its version)" ;;  # The tools below only exist in Plasma 6.
        *) die "Xen needs KDE Plasma 6; found $plasma. Nothing was changed." ;;
    esac
    for tool in kwriteconfig6 kreadconfig6 plasma-apply-lookandfeel; do
        has "$tool" || die "$tool was not found; it is a part of KDE Plasma 6. Nothing was changed."
    done
    find_package_manager
    check_parts

    if [ "$mode" = full ] && [ -n "$required$optional" ]; then
        say ""
        say "Installing packages:$required$optional"
        # The unquoted words are lists of options and packages.
        if [ -n "$required" ]; then sudo $install $unattended $required || die "The packages were not installed."; fi
        if [ -n "$optional" ]; then sudo $install $unattended $optional || say "Continuing without:$optional"; fi
        say ""
        say "Checking again"
        check_parts
    fi
    if [ -n "$missing" ]; then
        say ""
        case $missing in
            *and*) say "$missing are not installed. Nothing was changed." ;;
            *) say "$missing is not installed. Nothing was changed." ;;
        esac
        if [ -n "$required" ]; then
            say "Install what is missing, then run this again:"
            say "    sudo $install$required"
            if [ -e /run/ostree-booted ]; then say "New packages need a restart of the computer first."; fi
        else
            say "Install what is missing with your package manager, then run this again."
        fi
        if [ "$missing" = Kvantum ]; then
            say "Or install Xen without it. Application windows then use the Breeze style:"
            say "    $self --no-kvantum"
        fi
        exit 1
    fi
    if [ -n "$optional" ]; then say "  For the optional parts: sudo $install$optional"; fi
}

# Get the newest files, without the history of the repository.
download() {
    url="https://github.com/$REPO/archive/${ref:-HEAD}.tar.gz"
    has curl || has wget || die "curl or wget is required."
    has tar || die "tar is required."
    downloaded=$(mktemp -d "${TMPDIR:-/tmp}/xen-install.XXXXXX")
    say ""
    say "Downloading $url"
    if has curl; then curl -fL --progress-bar "$url"; else wget -O - "$url"; fi \
        | tar -xzf - -C "$downloaded" --strip-components=1 || die "The download failed. Nothing was changed."
    source=$downloaded
    [ -f "$source/scripts/installer.py" ] || die "${ref:-HEAD} is older than this installer. Use the install.sh of that version."
}

main() {
    set -eu
    mode=ask variant=dark system=0 kvantum=1 ref='' prefix=''
    while [ $# -gt 0 ]; do
        case $1 in
            --full|--full=dark) mode=full ;;
            --full=light) mode=full variant=light ;;
            --yes) [ "$mode" != ask ] || mode=yes ;;
            --update) mode=update ;;
            --system) system=1 ;;
            --light) variant=light ;;
            --dark) variant=dark ;;
            --no-kvantum) kvantum=0 ;;
            --ref|--prefix)
                [ $# -ge 2 ] || die "$1 needs a value."
                if [ "$1" = --ref ]; then ref=$2; else prefix=$2; fi
                shift ;;
            --ref=*) ref=${1#--ref=} ;;
            --prefix=*) prefix=${1#--prefix=} ;;
            -h|--help) usage; exit 0 ;;
            *) die "Unknown option: $1. See --help." ;;
        esac
        shift
    done
    case $mode in
        full) system=1 ;;
        yes) ;;
        *) [ "$system" = 0 ] || die "--system only works with --yes." ;;
    esac

    source='' downloaded='' self="curl -fsSL $RAW | sh -s --"
    case $0 in
        install.sh|*/install.sh)
            here=$(cd "$(dirname "$0")" && pwd)
            if [ -f "$here/scripts/installer.py" ]; then source=$here self=$here/install.sh; fi ;;
    esac
    [ -z "$source" ] || [ -z "$ref" ] || die "--ref only works when this script is run with curl."

    has python3 && python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' \
        || die "Python 3.12 or later is required. Nothing was changed."
    if [ -z "$prefix" ]; then
        [ "$(id -u)" -ne 0 ] || die "Run this as your normal desktop user; it asks for sudo when needed."
        [ "$mode" != ask ] || has_terminal || die "There is no terminal for the questions. Use --yes or --full."
        check_requirements
    fi
    [ -n "$source" ] || download

    if [ -n "$prefix" ]; then
        set -- "$source/scripts/manage.py" install --prefix "$prefix"
    else
        set -- "$source/scripts/installer.py" "$mode" "$variant"
        [ "$system" = 0 ] || set -- "$@" --system
    fi
    # With curl, the standard input is this script, so read the answers from the terminal.
    status=0
    if [ ! -t 0 ] && has_terminal; then python3 -B "$@" </dev/tty || status=$?
    else python3 -B "$@" || status=$?
    fi
    if [ -n "$downloaded" ]; then
        say "The downloaded files in $downloaded are no longer needed."
    fi
    exit "$status"
}

main "$@"
