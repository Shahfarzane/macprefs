from os.path import exists, join
from shutil import which
import logging as log
from macprefs.config import (
    get_macprefs_dir,
    get_home_dir,
    get_user,
    ensure_exists,
)
from macprefs.utils import copy_dir, execute_shell, ensure_dir_owned_by_user


# Registry of apps and their settings directories.
# Each app maps to a dict with:
#   "dirs": list of (source_dir, backup_subdir) tuples
#   "extensions_cli": optional CLI binary that supports --list-extensions / --install-extension
#   "exclude": optional list of dirs to exclude from rsync (relative to source)
# source_dir is relative to home unless it starts with /.
APP_REGISTRY = {
    "cursor": {
        "dirs": [
            ("Library/Application Support/Cursor/User/", "cursor/profile/"),
            (".cursor/", "cursor/dotdir/"),
        ],
        "extensions_cli": "cursor",
        "exclude": [
            "extensions/",
            "History/",
            "globalStorage/",
            "workspaceStorage/",
            "projects/",
            "ai-tracking/",
            "skills-cursor/",
            "plugins/",
            "ide_state.json",
            ".DS_Store",
        ],
    },
    "claude": {
        "dirs": [
            (".claude/", "claude/"),
        ],
        "exclude": [
            "projects/",
            "cache/",
            "file-history/",
            "sessions/",
            "session-env/",
            "shell-snapshots/",
            "paste-cache/",
            "backups/",
            "ide/",
            "plugins/",
            "telemetry/",
            "*.jsonl",
            "readout-*",
            "mcp-needs-auth-cache.json",
        ],
    },
    "codex": {
        "dirs": [
            (".codex/", "codex/"),
        ],
        "exclude": [
            "logs_*.sqlite*",
            "state_*.sqlite*",
            "models_cache.json",
            "sessions/",
            "shell_snapshots/",
            "sqlite/",
            "tmp/",
            "vendor_imports/",
            "session_index.jsonl",
            ".codex-global-state.json",
            "auth.json",
            ".personality_migration",
            ".DS_Store",
        ],
    },
    "gh": {
        "dirs": [
            (".config/gh/", "gh/"),
        ],
    },
    "bat": {
        "dirs": [
            (".config/bat/", "bat/"),
        ],
    },
    "shell_config": {
        "dirs": [
            (".config/shell/", "shell_config/"),
        ],
    },
    "mole_config": {
        "dirs": [
            (".config/mole/", "mole_config/"),
        ],
        "exclude": ["*.log", ".DS_Store"],
    },
    "eza": {
        "dirs": [
            (".config/eza/", "eza/"),
        ],
    },
    "op": {
        "dirs": [
            (".config/op/", "op/"),
        ],
        "exclude": ["op-daemon.sock"],
    },
}

EXTENSIONS_FILE = "extensions.txt"


def get_app_settings_backup_dir():
    return_val = join(get_macprefs_dir(), "app_settings/")
    ensure_exists(return_val)
    return return_val


def _resolve_source(relative_path):
    if relative_path.startswith("/"):
        return relative_path
    return join(get_home_dir(), relative_path)


def _backup_extensions(cli, dest):
    if not which(cli):
        log.warning("%s CLI not found, skipping extension list backup.", cli)
        return
    log.info("Saving %s extension list...", cli)
    output = execute_shell([cli, "--list-extensions"])
    extensions = [e.strip() for e in output.splitlines() if e.strip()]
    ext_file = join(dest, EXTENSIONS_FILE)
    with open(ext_file, "w") as f:
        f.write("\n".join(sorted(extensions)) + "\n")
    log.info("Saved %d extensions to %s", len(extensions), ext_file)


def _restore_extensions(cli, backup_base):
    ext_file = join(backup_base, EXTENSIONS_FILE)
    if not exists(ext_file):
        log.info("No extension list found at %s... skipping.", ext_file)
        return
    if not which(cli):
        log.warning("%s CLI not found, skipping extension install.", cli)
        return
    with open(ext_file, "r") as f:
        extensions = [e.strip() for e in f.readlines() if e.strip()]
    log.info("Installing %d %s extensions...", len(extensions), cli)
    for ext_id in extensions:
        log.info("  Installing %s...", ext_id)
        execute_shell(
            [cli, "--install-extension", ext_id], suppress_errors=True
        )


def backup(apps=None):
    apps = apps or list(APP_REGISTRY.keys())
    backup_base = get_app_settings_backup_dir()
    for app_name in apps:
        if app_name not in APP_REGISTRY:
            log.warning("Unknown app: %s (skipping)", app_name)
            continue
        app_conf = APP_REGISTRY[app_name]
        app_backup = join(backup_base, app_name)
        excludes = app_conf.get("exclude", [])
        for source_rel, backup_subdir in app_conf["dirs"]:
            source = _resolve_source(source_rel)
            if not exists(source):
                log.info("No %s dir found at %s... skipping.", app_name, source)
                continue
            dest = join(backup_base, backup_subdir)
            ensure_exists(dest)
            log.info("Backing up %s (%s)...", app_name, source)
            copy_dir(source, dest, excludes=excludes)
        if "extensions_cli" in app_conf:
            ensure_exists(app_backup)
            _backup_extensions(app_conf["extensions_cli"], app_backup)


def restore(apps=None):
    apps = apps or list(APP_REGISTRY.keys())
    backup_base = get_app_settings_backup_dir()
    user = get_user()
    for app_name in apps:
        if app_name not in APP_REGISTRY:
            log.warning("Unknown app: %s (skipping)", app_name)
            continue
        app_conf = APP_REGISTRY[app_name]
        app_backup = join(backup_base, app_name)
        for source_rel, backup_subdir in app_conf["dirs"]:
            backup_dir = join(backup_base, backup_subdir)
            if not exists(backup_dir):
                log.info("No backup found for %s at %s... skipping.", app_name, backup_dir)
                continue
            dest = _resolve_source(source_rel)
            log.info("Restoring %s (%s)...", app_name, dest)
            copy_dir(backup_dir, dest)
            ensure_dir_owned_by_user(dest, user)
        if "extensions_cli" in app_conf:
            _restore_extensions(app_conf["extensions_cli"], app_backup)
