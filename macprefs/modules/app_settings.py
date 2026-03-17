from os.path import exists, join
import logging as log
from macprefs.config import (
    get_macprefs_dir,
    get_home_dir,
    get_user,
    ensure_exists,
)
from macprefs.utils import copy_dir, ensure_dir_owned_by_user


# Registry of apps and their settings directories.
# Each app maps to a list of (source_dir, backup_subdir) tuples.
# source_dir is relative to home unless it starts with /.
APP_REGISTRY = {
    "cursor": [
        ("Library/Application Support/Cursor/User/", "cursor/profile/"),
        (".cursor/", "cursor/dotdir/"),
    ],
}


def get_app_settings_backup_dir():
    return_val = join(get_macprefs_dir(), "app_settings/")
    ensure_exists(return_val)
    return return_val


def _resolve_source(relative_path):
    if relative_path.startswith("/"):
        return relative_path
    return join(get_home_dir(), relative_path)


def backup(apps=None):
    apps = apps or list(APP_REGISTRY.keys())
    backup_base = get_app_settings_backup_dir()
    for app_name in apps:
        if app_name not in APP_REGISTRY:
            log.warning("Unknown app: %s (skipping)", app_name)
            continue
        for source_rel, backup_subdir in APP_REGISTRY[app_name]:
            source = _resolve_source(source_rel)
            if not exists(source):
                log.info("No %s dir found at %s... skipping.", app_name, source)
                continue
            dest = join(backup_base, backup_subdir)
            ensure_exists(dest)
            log.info("Backing up %s (%s)...", app_name, source)
            copy_dir(source, dest)


def restore(apps=None):
    apps = apps or list(APP_REGISTRY.keys())
    backup_base = get_app_settings_backup_dir()
    user = get_user()
    for app_name in apps:
        if app_name not in APP_REGISTRY:
            log.warning("Unknown app: %s (skipping)", app_name)
            continue
        for source_rel, backup_subdir in APP_REGISTRY[app_name]:
            backup_dir = join(backup_base, backup_subdir)
            if not exists(backup_dir):
                log.info("No backup found for %s at %s... skipping.", app_name, backup_dir)
                continue
            dest = _resolve_source(source_rel)
            log.info("Restoring %s (%s)...", app_name, dest)
            copy_dir(backup_dir, dest)
            ensure_dir_owned_by_user(dest, user)
