from os.path import join
from unittest.mock import patch, call, mock_open

from macprefs.config import get_home_dir, get_user
from macprefs.modules import app_settings

FAKE_BACKUP_DIR = "/fake/backup"


def _backup_base():
    return join(FAKE_BACKUP_DIR, "app_settings/")


def _home():
    return get_home_dir()


@patch('macprefs.modules.app_settings.which', return_value="/usr/local/bin/cursor")
@patch('macprefs.modules.app_settings.execute_shell', return_value="ext.one\next.two\n")
@patch('builtins.open', new_callable=mock_open)
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_all(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock,
                    open_mock, exec_mock, which_mock):
    app_settings.backup()
    base = _backup_base()
    home = _home()
    cursor_excludes = app_settings.APP_REGISTRY["cursor"]["exclude"]
    copy_dir_mock.assert_any_call(
        join(home, "Library/Application Support/Cursor/User/"),
        join(base, "cursor/profile/"),
        excludes=cursor_excludes,
    )
    copy_dir_mock.assert_any_call(
        join(home, ".cursor/"),
        join(base, "cursor/dotdir/"),
        excludes=cursor_excludes,
    )
    exec_mock.assert_called_once_with(["cursor", "--list-extensions"])
    open_mock.assert_called_once_with(
        join(base, "cursor", app_settings.EXTENSIONS_FILE), "w"
    )


@patch('macprefs.modules.app_settings.which', return_value="/usr/local/bin/cursor")
@patch('macprefs.modules.app_settings.execute_shell', return_value="ext.one\n")
@patch('builtins.open', new_callable=mock_open)
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_specific_app(macprefs_dir_mock, ensure_mock, exists_mock,
                             copy_dir_mock, open_mock, exec_mock, which_mock):
    app_settings.backup(apps=["cursor"])
    assert copy_dir_mock.call_count == 2


@patch('macprefs.modules.app_settings.which', return_value=None)
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_claude_excludes(macprefs_dir_mock, ensure_mock, exists_mock,
                                copy_dir_mock, which_mock):
    app_settings.backup(apps=["claude"])
    copy_dir_mock.assert_called_once()
    _, kwargs = copy_dir_mock.call_args
    assert "projects/" in kwargs["excludes"]
    assert "sessions/" in kwargs["excludes"]
    assert "*.jsonl" in kwargs["excludes"]


@patch('macprefs.modules.app_settings.which', return_value=None)
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_codex_excludes(macprefs_dir_mock, ensure_mock, exists_mock,
                               copy_dir_mock, which_mock):
    app_settings.backup(apps=["codex"])
    copy_dir_mock.assert_called_once()
    _, kwargs = copy_dir_mock.call_args
    assert "sessions/" in kwargs["excludes"]
    assert "tmp/" in kwargs["excludes"]
    assert "auth.json" in kwargs["excludes"]


@patch('macprefs.modules.app_settings.which', return_value=None)
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_simple_config_apps(macprefs_dir_mock, ensure_mock, exists_mock,
                                   copy_dir_mock, which_mock):
    """Apps without extensions_cli or excludes should back up their dirs."""
    app_settings.backup(apps=["gh"])
    assert copy_dir_mock.call_count == 1
    args, kwargs = copy_dir_mock.call_args
    assert "gh/" in args[0] or ".config/gh/" in args[0]


@patch('macprefs.modules.app_settings.which', return_value="/usr/local/bin/cursor")
@patch('macprefs.modules.app_settings.execute_shell', return_value="ext.one\n")
@patch('builtins.open', new_callable=mock_open)
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=False)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_skips_when_source_missing(macprefs_dir_mock, ensure_mock, exists_mock,
                                          copy_dir_mock, open_mock, exec_mock, which_mock):
    app_settings.backup()
    copy_dir_mock.assert_not_called()


@patch('macprefs.modules.app_settings.which', return_value="/usr/local/bin/cursor")
@patch('macprefs.modules.app_settings.execute_shell')
@patch('builtins.open', mock_open(read_data="ext.one\next.two\n"))
@patch('macprefs.modules.app_settings.ensure_dir_owned_by_user')
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_restore_all(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock,
                     own_mock, exec_mock, which_mock):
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
    # Should install both extensions
    exec_mock.assert_any_call(
        ["cursor", "--install-extension", "ext.one"], suppress_errors=True
    )
    exec_mock.assert_any_call(
        ["cursor", "--install-extension", "ext.two"], suppress_errors=True
    )


@patch('macprefs.modules.app_settings.which', return_value="/usr/local/bin/cursor")
@patch('macprefs.modules.app_settings.execute_shell')
@patch('macprefs.modules.app_settings.ensure_dir_owned_by_user')
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=False)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_restore_skips_when_backup_missing(macprefs_dir_mock, ensure_mock, exists_mock,
                                           copy_dir_mock, own_mock, exec_mock, which_mock):
    app_settings.restore()
    copy_dir_mock.assert_not_called()
    own_mock.assert_not_called()
    # extensions.txt also doesn't exist, so no install calls
    exec_mock.assert_not_called()


@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_unknown_app_skipped(macprefs_dir_mock, ensure_mock, exists_mock, copy_dir_mock):
    app_settings.backup(apps=["nonexistent_app"])
    copy_dir_mock.assert_not_called()


@patch('macprefs.modules.app_settings.which', return_value=None)
@patch('macprefs.modules.app_settings.execute_shell')
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_backup_skips_extensions_when_cli_missing(macprefs_dir_mock, ensure_mock,
                                                  exists_mock, copy_dir_mock,
                                                  exec_mock, which_mock):
    app_settings.backup()
    # All dirs still backed up (2 cursor + 8 other apps = 10)
    assert copy_dir_mock.call_count == 10
    # But --list-extensions not called
    exec_mock.assert_not_called()


@patch('macprefs.modules.app_settings.which', return_value=None)
@patch('macprefs.modules.app_settings.execute_shell')
@patch('builtins.open', mock_open(read_data="ext.one\n"))
@patch('macprefs.modules.app_settings.ensure_dir_owned_by_user')
@patch('macprefs.modules.app_settings.copy_dir')
@patch('macprefs.modules.app_settings.exists', return_value=True)
@patch('macprefs.modules.app_settings.ensure_exists')
@patch('macprefs.modules.app_settings.get_macprefs_dir', return_value=FAKE_BACKUP_DIR)
def test_restore_skips_extensions_when_cli_missing(macprefs_dir_mock, ensure_mock,
                                                   exists_mock, copy_dir_mock,
                                                   own_mock, exec_mock, which_mock):
    app_settings.restore()
    # All dirs still restored (2 cursor + 8 other apps = 10)
    assert copy_dir_mock.call_count == 10
    # But no install calls
    exec_mock.assert_not_called()
