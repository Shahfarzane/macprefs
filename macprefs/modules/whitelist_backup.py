import logging as log
from os.path import exists, join

from macprefs.config import (
    get_home_dir,
    get_whitelist_backup_dir,
    get_whitelist,
    ensure_exists,
)
from macprefs.utils import copy_dir, ensure_dir_owned_by_user
from macprefs.interactive import UNIVERSAL_EXCLUDES


def backup():
    """Back up all whitelisted directories."""
    entries = get_whitelist()
    if not entries:
        log.info("No whitelist entries configured. Use 'macprefs backup --select' to add directories.")
        return

    backup_base = get_whitelist_backup_dir()

    for entry in entries:
        path = entry["path"]
        label = entry.get("label", path)
        excludes = entry.get("excludes", []) + UNIVERSAL_EXCLUDES

        source = join(get_home_dir(), path)
        if not exists(source):
            log.info("Whitelist source not found: %s... skipping.", source)
            continue

        # Use the path as backup subdir, stripping leading dots
        subdir = path.strip("/").lstrip(".")
        dest = join(backup_base, subdir + "/")
        ensure_exists(dest)
        log.info("Backing up whitelist entry: %s (%s)...", label, source)
        copy_dir(source, dest, excludes=excludes)

    log.info("Whitelist backup complete.")


def restore():
    """Restore all whitelisted directories."""
    entries = get_whitelist()
    if not entries:
        log.info("No whitelist entries configured.")
        return

    backup_base = get_whitelist_backup_dir()
    import getpass

    user = getpass.getuser()

    for entry in entries:
        path = entry["path"]
        label = entry.get("label", path)

        subdir = path.strip("/").lstrip(".")
        backup_dir = join(backup_base, subdir + "/")

        if not exists(backup_dir):
            log.info("No backup found for %s at %s... skipping.", label, backup_dir)
            continue

        dest = join(get_home_dir(), path)
        log.info("Restoring whitelist entry: %s (%s)...", label, dest)
        copy_dir(backup_dir, dest)
        ensure_dir_owned_by_user(dest, user)

    log.info("Whitelist restore complete.")
