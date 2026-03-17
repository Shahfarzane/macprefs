# macprefs

Backup and restore your Mac system and app preferences.

## Installation

### Homebrew (recommended)

```bash
brew tap Shahfarzane/formulas
brew install macprefs
```

### Script

```bash
curl -fsSL https://raw.githubusercontent.com/Shahfarzane/macprefs/master/install.sh | bash
```

Options:

```bash
# Install specific version
curl -fsSL ... | bash -s 2.2.0

# Install from master branch
curl -fsSL ... | bash -s latest

# Custom install prefix
curl -fsSL ... | bash -s -- --prefix ~/.local/bin

# Update existing installation
bash install.sh --update

# Uninstall
bash install.sh --uninstall
```

## Quick Start

```bash
mp                            # interactive menu
mp backup                     # back up everything
mp backup --select            # pick directories interactively
mp restore                    # restore everything
mp touchid                    # Touch ID for sudo
mp config                     # view/set backup directory
```

`mp` is a shorthand for `macprefs`. If `mp` conflicts with another tool on your system, the installer skips it automatically — use `macprefs` directly instead.

## What Gets Backed Up

- **System preferences** — power management, system configuration
- **Startup items** — user/system launch agents and daemons
- **Dotfiles** — `$HOME/.*` (e.g. `.zshrc`, `.gitconfig`)
- **SSH** — `~/.ssh/`
- **Shared file lists** — Finder sidebar favorites
- **Preferences** — `~/Library/Preferences/`
- **App Store preferences**
- **Internet accounts** — `~/Library/Accounts/`
- **App settings** — see [App Settings Registry](#app-settings-registry)
- **Whitelisted directories** — custom selection via `--select`

## Configuration

```bash
macprefs config --backup-dir ~/Backups
# or
export MACPREFS_BACKUP_DIR="$HOME/Backups"
```

Default backup directory: `~/Backups`

## App Settings Registry

The following apps are automatically backed up and restored via `app_settings`:

| App | What's backed up | Excluded |
|-----|-----------------|----------|
| **cursor** | `~/Library/Application Support/Cursor/User/`, `~/.cursor/`, extension list | `extensions/`, `History/`, `globalStorage/`, `workspaceStorage/`, `projects/`, `ai-tracking/` |
| **claude** | `~/.claude/` (settings, config) | `projects/`, `cache/`, sessions, telemetry, `*.jsonl` |
| **codex** | `~/.codex/` (config, instructions, skills, memories) | databases, `sessions/`, `tmp/`, `auth.json`, `.DS_Store` |
| **gh** | `~/.config/gh/` | — |
| **bat** | `~/.config/bat/` | — |
| **shell_config** | `~/.config/shell/` | — |
| **mole_config** | `~/.config/mole/` | `*.log`, `.DS_Store` |
| **eza** | `~/.config/eza/` | — |
| **op** | `~/.config/op/` | `op-daemon.sock` |

Back up specific apps only:

```bash
macprefs backup -t app_settings    # all registered apps
```

## Touch ID

```bash
mp touchid                    # interactive toggle
mp touchid enable             # enable Touch ID for sudo
mp touchid disable            # disable Touch ID for sudo
mp touchid status             # check current status
```

## Requirements

- macOS 10.9+
- Python 3.8+
- rsync

## Contributing

```bash
# Fork and clone, then:
pdm install
pdm run test
pdm run lint
```

## License

[Unlicense](https://unlicense.org/) — public domain.

## Credits

Built on the work of [Clint M](https://github.com/clintmod/macprefs).
