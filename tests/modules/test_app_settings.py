from os.path import join
from unittest.mock import patch, call

from macprefs.config import get_home_dir, get_user
from macprefs.modules import app_settings

FAKE_BACKUP_DIR = "/fake/backup"


def _backup_base():
    return join(FAKE_BACKUP_DIR, "app_settings/")


def _home():
    return get_home_dir()


@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_all(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock):
    app_settings.backup()
    base = _backup_base()
    home = _home()
    copy_dir_mock.assert_any_call(
        join(home, "Library/Application Support/Cursor/User/"),
        join(base, "cursor/profile/"),
    )
    copy_dir_mock.assert_any_call(
        join(home, ".cursor/"),
        join(base, "cursor/dotdir/"),
    )


@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_specific_app(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock):
    app_settings.backup(apps=["cursor"])
    assert copy_dir_mock.call_count == 2


@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=False)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_skips_when_source_missing(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock):
    app_settings.backup()
    copy_dir_mock.assert_not_called()


@patch('macprefs.modules.app_settings.ensure_dir_owned_by_user')
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_restore_all(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock, own_mock):
    app_settings.restore()
    base = _backup_base()
    home = _home()
    user = get_user()
    profile_dest = join(home, "Library/Application Support/Cursor/User/")
    dotdir_dest = join(home, ".cursor/")
    copy_dir_mock.assert_any_call(
        join(base, "cursor/profile/"),
        profile_dest,
    )
    copy_dir_mock.assert_any_call(
        join(base, "cursor/dotdir/"),
        dotdir_dest,
    )
    own_mock.assert_any_call(profile_dest, user)
    own_mock.assert_any_call(dotdir_dest, user)


@patch('macprefs.modules.app_settings.ensure_dir_owned_by_user')
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=False)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_restore_skips_when_backup_missing(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock, own_mock):
    app_settings.restore()
    copy_dir_mock.assert_not_called()
    own_mock.assert_not_called()


@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_unknown_app_skipped(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock):
    app_settings.backup(apps=["nonexistent_app"])
    copy_dir_mock.assert_not_called()
