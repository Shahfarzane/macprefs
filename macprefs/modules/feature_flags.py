from os.path import exists
import logging as log
from macprefs.config import (
    get_feature_flags_dir,
    get_feature_flags_backup_dir,
    ensure_exists,
)
from macprefs.utils import copy_dir, ensure_dir_owned_by_user


def backup():
    source = get_feature_flags_dir()
    if not exists(source):
        log.info("No FeatureFlags dir found... skipping.")
        return
    log.info("Backing up feature flags...")
    dest = get_feature_flags_backup_dir()
    ensure_exists(dest)
    copy_dir(source, dest, with_sudo=True)


def restore():
    source = get_feature_flags_backup_dir()
    if not exists(source):
        log.info("No FeatureFlags backup found... skipping.")
        return
    log.info("Restoring feature flags...")
    dest = get_feature_flags_dir()
    copy_dir(source, dest, with_sudo=True)
    ensure_dir_owned_by_user(dest, "root:wheel", "644")
