#!/bin/bash
# macprefs - Standalone installer.
# Installs macprefs into an isolated venv and symlinks binaries.
# Supports install, update, and uninstall.
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/Shahfarzane/macprefs/master/install.sh | bash
#   curl -fsSL ... | bash -s latest      # install from master
#   curl -fsSL ... | bash -s 2.2.0       # install specific version

set -euo pipefail

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log_info()    { echo -e "${BLUE}|${NC} $1"; }
log_success() { echo -e "${GREEN}✓${NC} $1"; }
log_warning() { echo -e "${YELLOW}!${NC} $1"; }
log_error()   { echo -e "${RED}✗${NC} $1"; }

INSTALL_DIR="/usr/local/bin"
VENV_DIR="$HOME/.local/share/macprefs/venv"
REPO_URL="https://github.com/Shahfarzane/macprefs"
VERSION=""
ACTION="install"

needs_sudo() {
    if [[ -e "$INSTALL_DIR" ]]; then
        [[ ! -w "$INSTALL_DIR" ]]
        return
    fi
    local parent_dir
    parent_dir="$(dirname "$INSTALL_DIR")"
    [[ ! -w "$parent_dir" ]]
}

maybe_sudo() {
    if needs_sudo; then
        sudo "$@"
    else
        "$@"
    fi
}

parse_args() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --prefix)
                INSTALL_DIR="${2:?Missing value for --prefix}"
                shift 2
                ;;
            --uninstall)
                ACTION="uninstall"
                shift
                ;;
            --update)
                ACTION="update"
                shift
                ;;
            --help | -h)
                echo "Usage: install.sh [OPTIONS] [VERSION]"
                echo ""
                echo "Options:"
                echo "  --prefix DIR    Install binaries to DIR (default: /usr/local/bin)"
                echo "  --update        Update existing installation"
                echo "  --uninstall     Remove macprefs"
                echo "  --help          Show this help"
                echo ""
                echo "Version:"
                echo "  latest          Install from master branch"
                echo "  X.Y.Z           Install specific version"
                echo "  (omit)          Install latest release"
                exit 0
                ;;
            latest | main)
                VERSION="main"
                shift
                ;;
            [0-9]* | v[0-9]*)
                VERSION="${1#v}"
                shift
                ;;
            *)
                log_error "Unknown option: $1"
                exit 1
                ;;
        esac
    done
}

check_requirements() {
    if [[ "$OSTYPE" != "darwin"* ]]; then
        log_error "macprefs is designed for macOS only"
        exit 1
    fi

    if ! command -v python3 > /dev/null 2>&1; then
        log_error "Python 3 is required. Install it with: brew install python"
        exit 1
    fi

    local py_version
    py_version=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    local py_major py_minor
    py_major=$(echo "$py_version" | cut -d. -f1)
    py_minor=$(echo "$py_version" | cut -d. -f2)
    if [[ "$py_major" -lt 3 ]] || [[ "$py_major" -eq 3 && "$py_minor" -lt 8 ]]; then
        log_error "Python 3.8+ required (found $py_version)"
        exit 1
    fi

    if ! command -v rsync > /dev/null 2>&1; then
        log_error "rsync is required but not found"
        exit 1
    fi

    if command -v brew > /dev/null 2>&1 && brew list macprefs > /dev/null 2>&1; then
        log_warning "macprefs is installed via Homebrew"
        echo ""
        echo "Choose one:"
        echo -e "  1. Update via Homebrew: ${GREEN}brew upgrade macprefs${NC}"
        echo -e "  2. Switch to manual: ${GREEN}brew uninstall macprefs${NC} then re-run this"
        echo ""
        exit 1
    fi
}

resolve_pip_source() {
    if [[ "$VERSION" == "main" ]]; then
        echo "git+${REPO_URL}.git@master"
    elif [[ -n "$VERSION" ]]; then
        echo "${REPO_URL}/releases/download/v${VERSION}/macprefs-${VERSION}.tar.gz"
    else
        # Resolve latest release from GitHub API
        local latest
        latest=$(curl -fsSL --connect-timeout 5 \
            "${REPO_URL/github.com/api.github.com\/repos}/releases/latest" 2>/dev/null \
            | sed -n 's/.*"tag_name":[[:space:]]*"\([^"]*\)".*/\1/p' | head -1)
        latest="${latest#v}"
        if [[ -z "$latest" ]]; then
            log_error "Could not determine latest version. Specify a version: bash install.sh 2.2.0"
            exit 1
        fi
        echo "${REPO_URL}/releases/download/v${latest}/macprefs-${latest}.tar.gz"
    fi
}

create_venv() {
    if [[ -d "$VENV_DIR" ]]; then
        log_info "Using existing venv at $VENV_DIR"
        return
    fi

    mkdir -p "$(dirname "$VENV_DIR")"
    log_info "Creating Python venv..."
    python3 -m venv "$VENV_DIR"
    log_success "Created venv at $VENV_DIR"
}

install_package() {
    local pip_source
    pip_source=$(resolve_pip_source)

    log_info "Installing macprefs..."
    "$VENV_DIR/bin/pip" install --upgrade pip > /dev/null 2>&1

    if [[ "$VERSION" == "main" ]]; then
        "$VENV_DIR/bin/pip" install --force-reinstall "$pip_source" 2>&1 | tail -1
    elif [[ "$ACTION" == "update" ]]; then
        "$VENV_DIR/bin/pip" install --upgrade "$pip_source" 2>&1 | tail -1
    else
        "$VENV_DIR/bin/pip" install "$pip_source" 2>&1 | tail -1
    fi
}

link_binaries() {
    if [[ ! -d "$INSTALL_DIR" ]]; then
        maybe_sudo mkdir -p "$INSTALL_DIR"
    fi

    if needs_sudo; then
        log_info "Admin access required for $INSTALL_DIR"
    fi

    for cmd in macprefs mp; do
        if [[ -f "$VENV_DIR/bin/$cmd" ]]; then
            # Check for existing command not owned by us
            if [[ "$cmd" == "mp" ]] && command -v mp > /dev/null 2>&1; then
                local existing_mp
                existing_mp=$(command -v mp)
                if [[ ! -L "$existing_mp" ]] || [[ "$(readlink "$existing_mp")" != *macprefs* ]]; then
                    log_warning "'mp' already exists at $existing_mp"
                    log_warning "Skipping mp shorthand. Use 'macprefs' instead, or remove the conflict and re-run."
                    continue
                fi
            fi
            maybe_sudo ln -sf "$VENV_DIR/bin/$cmd" "$INSTALL_DIR/$cmd"
            log_success "Linked $cmd -> $INSTALL_DIR/$cmd"
        fi
    done
}

verify_installation() {
    if "$INSTALL_DIR/macprefs" --version > /dev/null 2>&1; then
        local version
        version=$("$INSTALL_DIR/macprefs" --version 2>&1)
        log_success "macprefs $version installed successfully"
    else
        log_error "Installation verification failed"
        exit 1
    fi
}

perform_install() {
    check_requirements
    create_venv
    install_package
    link_binaries
    verify_installation

    echo ""
    echo "Usage:"
    echo "  mp                           # Interactive menu"
    echo "  mp backup                    # Back up all preferences"
    echo "  mp backup --select           # Pick directories to back up"
    echo "  mp restore                   # Restore preferences"
    echo "  mp touchid                   # Configure Touch ID for sudo"
    echo "  mp config                    # View configuration"
    echo "  mp --help                    # Show all commands"
    echo ""
}

perform_update() {
    if [[ ! -d "$VENV_DIR" ]]; then
        log_warning "macprefs not installed via install.sh. Running fresh install."
        perform_install
        return
    fi

    check_requirements
    install_package
    link_binaries
    verify_installation
}

perform_uninstall() {
    echo -e "This will remove macprefs from your system."
    read -rp "Continue? [y/N] " confirm
    if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
        echo "Cancelled."
        exit 0
    fi

    for cmd in macprefs mp; do
        if [[ -L "$INSTALL_DIR/$cmd" ]]; then
            maybe_sudo rm -f "$INSTALL_DIR/$cmd"
            log_success "Removed $INSTALL_DIR/$cmd"
        fi
    done

    if [[ -d "$VENV_DIR" ]]; then
        rm -rf "$VENV_DIR"
        log_success "Removed venv at $VENV_DIR"
    fi

    # Clean up parent dir if empty
    local share_dir
    share_dir="$(dirname "$VENV_DIR")"
    if [[ -d "$share_dir" ]] && [[ -z "$(ls -A "$share_dir")" ]]; then
        rmdir "$share_dir"
    fi

    log_success "macprefs uninstalled"
}

parse_args "$@"

case "$ACTION" in
    install) perform_install ;;
    update)  perform_update  ;;
    uninstall) perform_uninstall ;;
esac
