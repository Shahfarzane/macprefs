import argparse
import sys
import logging as log

from macprefs.config import get_macprefs_dir, get_config, save_config, save_whitelist
from macprefs.modules import (
    dotfiles,
    preferences,
    shared_file_lists,
    system_preferences,
    ssh_files,
    startup_items,
    app_store_preferences,
    internet_accounts,
    app_settings,
    whitelist_backup,
    feature_flags,
)
from macprefs import touchid
from macprefs.__init__ import __version__

preference_choices = [
    "system_preferences",
    "startup_items",
    "dotfiles",
    "shared_file_lists",
    "ssh_files",
    "preferences",
    "app_store_preferences",
    "internet_accounts",
    "app_settings",
    "whitelist",
    "feature_flags",
]


def backup(choices=None, select=False):
    choices = choices or []

    if select:
        _run_backup_selector()
        return

    if not choices or "system_preferences" in choices:
        system_preferences.backup()
    if not choices or "startup_items" in choices:
        startup_items.backup()
    if not choices or "dotfiles" in choices:
        dotfiles.backup()
    if not choices or "shared_file_lists" in choices:
        shared_file_lists.backup()
    if not choices or "ssh_files" in choices:
        ssh_files.backup()
    if not choices or "preferences" in choices:
        preferences.backup()
    if not choices or "app_store_preferences" in choices:
        app_store_preferences.backup()
    if not choices or "internet_accounts" in choices:
        internet_accounts.backup()
    if not choices or "app_settings" in choices:
        app_settings.backup()
    if not choices or "whitelist" in choices:
        whitelist_backup.backup()
    if not choices or "feature_flags" in choices:
        feature_flags.backup()
    print("Backup Complete.")


def restore(choices=None):
    choices = choices or []
    if not choices or "system_preferences" in choices:
        system_preferences.restore()
    if not choices or "startup_items" in choices:
        startup_items.restore()
    if not choices or "dotfiles" in choices:
        dotfiles.restore()
    if not choices or "shared_file_lists" in choices:
        shared_file_lists.restore()
    if not choices or "ssh_files" in choices:
        ssh_files.restore()
    if not choices or "preferences" in choices:
        preferences.restore()
    if not choices or "app_store_preferences" in choices:
        app_store_preferences.restore()
    if not choices or "internet_accounts" in choices:
        internet_accounts.restore()
    if not choices or "app_settings" in choices:
        app_settings.restore()
    if not choices or "whitelist" in choices:
        whitelist_backup.restore()
    if not choices or "feature_flags" in choices:
        feature_flags.restore()
    print("Restore Complete.")


def _run_backup_selector():
    from macprefs.interactive import is_interactive_available, show_backup_selector
    from macprefs.modules.app_settings import APP_REGISTRY

    if not is_interactive_available():
        print("Interactive mode not available (no TTY or simple-term-menu not installed).")
        return

    selected = show_backup_selector(APP_REGISTRY)
    if not selected:
        print("No directories selected.")
        return

    # Separate registry entries from custom dirs
    registry_apps = [s for s in selected if s in APP_REGISTRY]
    custom_dirs = [s for s in selected if s not in APP_REGISTRY]

    if registry_apps:
        app_settings.backup(apps=registry_apps)

    if custom_dirs:
        entries = [{"path": d, "label": d} for d in custom_dirs]
        save_whitelist(entries)
        whitelist_backup.backup()

    print("Backup Complete.")


def _handle_touchid(args):
    if hasattr(args, "touchid_action") and args.touchid_action:
        action = args.touchid_action
        if action == "enable":
            touchid.enable()
        elif action == "disable":
            touchid.disable()
        elif action == "status":
            print(touchid.get_status())
    else:
        touchid.interactive_toggle()


def configure(backup_dir=None):
    if backup_dir:
        save_config({"backup_dir": backup_dir})
        print(f"Backup directory set to: {backup_dir}")
    else:
        config = get_config()
        current = get_macprefs_dir()
        print(f"Backup directory: {current}")
        if config.get("backup_dir"):
            print(f"  (from config file)")
        else:
            print(f"  (default)")


def invoke_func(args):
    if args.func is not None:
        if args.name == "backup":
            select = getattr(args, "select", False)
            args.func(args.t, select=select)
        elif args.name == "restore":
            args.func(args.t)
        elif args.name == "config":
            args.func(backup_dir=args.backup_dir)
        elif args.name == "touchid":
            args.func(args)
        else:
            args.func()


def configure_logging(verbose):
    if verbose > 0:
        log.basicConfig(format="%(message)s", level=log.DEBUG)
        log.debug("Verbose logging enabled")
    else:
        log.basicConfig(format="%(message)s", level=log.INFO)


def _run_interactive():
    from macprefs.interactive import is_interactive_available, show_main_menu

    if not is_interactive_available():
        return False

    action = show_main_menu()
    if action is None:
        return True

    if action == "backup":
        backup()
    elif action == "restore":
        restore()
    elif action == "config":
        configure()
    elif action == "touch_id":
        touchid.interactive_toggle()

    return True


def main():
    backup_dir = get_macprefs_dir()
    parser = argparse.ArgumentParser(
        prog="macprefs",
        description="backup and restore mac system preferences",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--verbose", "-v", action="count", help="log everything to the console"
    )

    subparsers = parser.add_subparsers(title="commands", metavar="")

    backup_parser = subparsers.add_parser(
        "backup", help="backup preferences to " + backup_dir
    )
    backup_parser.set_defaults(name="backup", func=backup)
    backup_parser.add_argument(
        "-t",
        nargs="*",
        metavar="type",
        help="preferences you want to backup",
        choices=preference_choices,
        action="extend",
    )
    backup_parser.add_argument(
        "--select",
        action="store_true",
        help="interactively select directories to back up",
    )

    restore_parser = subparsers.add_parser(
        "restore", help="restore preferences from " + backup_dir
    )
    restore_parser.set_defaults(name="restore", func=restore)
    restore_parser.add_argument(
        "-t",
        nargs="*",
        metavar="type",
        help="preferences you want to restore",
        choices=preference_choices,
        action="extend",
    )

    config_parser = subparsers.add_parser(
        "config", help="view or update macprefs configuration"
    )
    config_parser.set_defaults(name="config", func=configure)
    config_parser.add_argument(
        "--backup-dir",
        metavar="path",
        help="set the backup directory",
    )

    touchid_parser = subparsers.add_parser(
        "touchid", help="configure Touch ID for sudo"
    )
    touchid_parser.set_defaults(name="touchid", func=_handle_touchid)
    touchid_parser.add_argument(
        "touchid_action",
        nargs="?",
        choices=["enable", "disable", "status"],
        help="action to perform (omit for interactive toggle)",
    )

    if len(sys.argv) == 1:
        if _run_interactive():
            sys.exit(0)
        parser.print_help()
        sys.exit(0)
    args = parser.parse_args()
    verbosity = 0 if args.verbose is None else args.verbose
    configure_logging(verbosity)
    invoke_func(args)


if __name__ == "__main__":
    main()
