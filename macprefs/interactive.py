import os
import sys
import logging as log

UNIVERSAL_EXCLUDES = [
    "node_modules/",
    "__pycache__/",
    ".venv/",
    ".git/",
    ".DS_Store",
    "Caches/",
    "Cache/",
    "CachedData/",
    "*.sqlite*",
    "tmp/",
    ".Trash/",
]


def is_interactive_available():
    """Check if interactive menus can be shown."""
    if not sys.stdin.isatty():
        return False
    try:
        from simple_term_menu import TerminalMenu  # noqa: F401

        return True
    except ImportError:
        return False


def show_main_menu():
    """Show the main interactive menu. Returns selected action string or None."""
    try:
        from simple_term_menu import TerminalMenu
    except ImportError:
        return None

    options = ["Backup", "Restore", "Config", "Touch ID", "Quit"]
    menu = TerminalMenu(
        options,
        title="macprefs",
    )
    idx = menu.show()
    if idx is None or options[idx] == "Quit":
        return None
    return options[idx].lower().replace(" ", "_")


def show_backup_selector(registry_entries):
    """Show multi-select menu for backup targets. Returns list of selected keys."""
    try:
        from simple_term_menu import TerminalMenu
    except ImportError:
        return []

    options = list(registry_entries)
    options.append("[Browse ~/]")

    menu = TerminalMenu(
        options,
        title="Select directories to back up (Space to select, Enter to confirm)",
        multi_select=True,
        show_multi_select_hint=True,
    )
    selected = menu.show()
    if selected is None:
        return []

    if isinstance(selected, int):
        selected = (selected,)

    result = []
    browse_requested = False
    for idx in selected:
        if options[idx] == "[Browse ~/]":
            browse_requested = True
        else:
            result.append(options[idx])

    if browse_requested:
        browsed = browse_home_directories()
        result.extend(browsed)

    return result


def browse_home_directories():
    """Scan ~/ for directories and show multi-select. Returns list of relative dir paths."""
    try:
        from simple_term_menu import TerminalMenu
    except ImportError:
        return []

    home = os.path.expanduser("~")
    skip = {".Trash", "Library", "Applications", "Desktop", "Documents",
            "Downloads", "Movies", "Music", "Pictures", "Public"}

    dirs = []
    try:
        for entry in sorted(os.listdir(home)):
            full = os.path.join(home, entry)
            if os.path.isdir(full) and entry not in skip:
                dirs.append(entry + "/")
    except OSError:
        return []

    if not dirs:
        return []

    menu = TerminalMenu(
        dirs,
        title="Select directories from ~/ (Space to select, Enter to confirm)",
        multi_select=True,
        show_multi_select_hint=True,
    )
    selected = menu.show()
    if selected is None:
        return []

    if isinstance(selected, int):
        selected = (selected,)

    return [dirs[i] for i in selected]
