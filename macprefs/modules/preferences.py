from os.path import exists
import logging as log
from macprefs.config import (
    get_preferences_backup_dir,
    get_preferences_dir,
    get_user,
)
from macprefs.utils import copy_dir, ensure_dir_owned_by_user


def backup():
    source = get_preferences_dir()
    if not exists(source):
        log.info("No preferences dir found... skipping.")
        return
    log.info("Backing up preferences (.plist)...")
    dest = get_preferences_backup_dir()
    copy_dir(source, dest)


def restore():
    source = get_preferences_backup_dir()
    if not exists(source):
        log.info("No preferences backup found... skipping.")
        return
    log.info("Restoring preferences (.plist)...")
    dest = get_preferences_dir()
    copy_dir(source, dest, with_sudo=True)
    ensure_dir_owned_by_user(dest, get_user())
