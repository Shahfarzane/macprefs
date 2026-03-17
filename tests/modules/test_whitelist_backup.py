from os.path import join
from unittest.mock import patch, call

from macprefs.modules import whitelist_backup

FAKE_BACKUP_DIR = "/fake/backup"
FAKE_HOME = "/Users/testuser/"


@patch("macprefs.modules.whitelist_backup.get_whitelist", return_value=[])
def test_backup_no_entries(whitelist_mock):
    whitelist_backup.backup()
    # Should not raise, just log


@patch("macprefs.modules.whitelist_backup.copy_dir")
@patch("macprefs.modules.whitelist_backup.ensure_exists")
@patch("macprefs.modules.whitelist_backup.exists", return_value=True)
@patch("macprefs.modules.whitelist_backup.get_home_dir", return_value=FAKE_HOME)
@patch("macprefs.modules.whitelist_backup.get_whitelist_backup_dir",
       return_value=join(FAKE_BACKUP_DIR, "whitelist/"))
@patch("macprefs.modules.whitelist_backup.get_whitelist", return_value=[
    {"path": ".myapp/", "label": "My App", "excludes": ["cache/"]},
])
def test_backup_with_entries(whitelist_mock, backup_dir_mock, home_mock,
                             exists_mock, ensure_mock, copy_dir_mock):
    whitelist_backup.backup()
    copy_dir_mock.assert_called_once()
    args, kwargs = copy_dir_mock.call_args
    assert args[0] == join(FAKE_HOME, ".myapp/")
    assert "myapp/" in args[1]
    assert "cache/" in kwargs["excludes"]
    # Universal excludes should also be present
    assert "node_modules/" in kwargs["excludes"]


@patch("macprefs.modules.whitelist_backup.copy_dir")
@patch("macprefs.modules.whitelist_backup.ensure_exists")
@patch("macprefs.modules.whitelist_backup.exists", return_value=False)
@patch("macprefs.modules.whitelist_backup.get_home_dir", return_value=FAKE_HOME)
@patch("macprefs.modules.whitelist_backup.get_whitelist_backup_dir",
       return_value=join(FAKE_BACKUP_DIR, "whitelist/"))
@patch("macprefs.modules.whitelist_backup.get_whitelist", return_value=[
    {"path": ".myapp/", "label": "My App"},
])
def test_backup_skips_missing_source(whitelist_mock, backup_dir_mock, home_mock,
                                     exists_mock, ensure_mock, copy_dir_mock):
    whitelist_backup.backup()
    copy_dir_mock.assert_not_called()


@patch("macprefs.modules.whitelist_backup.get_whitelist", return_value=[])
def test_restore_no_entries(whitelist_mock):
    whitelist_backup.restore()


@patch("macprefs.modules.whitelist_backup.ensure_dir_owned_by_user")
@patch("macprefs.modules.whitelist_backup.copy_dir")
@patch("macprefs.modules.whitelist_backup.exists", return_value=True)
@patch("macprefs.modules.whitelist_backup.get_home_dir", return_value=FAKE_HOME)
@patch("macprefs.modules.whitelist_backup.get_whitelist_backup_dir",
       return_value=join(FAKE_BACKUP_DIR, "whitelist/"))
@patch("macprefs.modules.whitelist_backup.get_whitelist", return_value=[
    {"path": ".myapp/", "label": "My App"},
])
@patch("getpass.getuser", return_value="testuser")
def test_restore_with_entries(user_mock, whitelist_mock, backup_dir_mock,
                              home_mock, exists_mock, copy_dir_mock, own_mock):
    whitelist_backup.restore()
    copy_dir_mock.assert_called_once()
    own_mock.assert_called_once()
    args = copy_dir_mock.call_args[0]
    assert "myapp/" in args[0]
    assert args[1] == join(FAKE_HOME, ".myapp/")


@patch("macprefs.modules.whitelist_backup.ensure_dir_owned_by_user")
@patch("macprefs.modules.whitelist_backup.copy_dir")
@patch("macprefs.modules.whitelist_backup.exists", return_value=False)
@patch("macprefs.modules.whitelist_backup.get_home_dir", return_value=FAKE_HOME)
@patch("macprefs.modules.whitelist_backup.get_whitelist_backup_dir",
       return_value=join(FAKE_BACKUP_DIR, "whitelist/"))
@patch("macprefs.modules.whitelist_backup.get_whitelist", return_value=[
    {"path": ".myapp/", "label": "My App"},
])
@patch("getpass.getuser", return_value="testuser")
def test_restore_skips_missing_backup(user_mock, whitelist_mock, backup_dir_mock,
                                      home_mock, exists_mock, copy_dir_mock, own_mock):
    whitelist_backup.restore()
    copy_dir_mock.assert_not_called()
    own_mock.assert_not_called()
