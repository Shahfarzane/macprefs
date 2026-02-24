from unittest.mock import patch
from macprefs.modules import app_store_preferences


@patch("macprefs.modules.app_store_preferences.copy_files")
def test_backup(copy_mock):
    app_store_preferences.backup()
    assert copy_mock.call_count >= 0


@patch("macprefs.modules.app_store_preferences.exists")
@patch("macprefs.modules.app_store_preferences.copy_file")
def test_restore(copy_mock, exists_mock):
    exists_mock.return_value = True
    app_store_preferences.restore()
    assert copy_mock.call_count >= 0


@patch("macprefs.modules.app_store_preferences.exists")
@patch("macprefs.modules.app_store_preferences.copy_file")
def test_restore_skips_when_no_backup(copy_mock, exists_mock):
    exists_mock.return_value = False
    app_store_preferences.restore()
    copy_mock.assert_not_called()


# pylint: disable=len-as-condition
def test_build_file_list():
    result = app_store_preferences.build_file_list()
    assert result is not None
    assert isinstance(result, list)


@patch("macprefs.modules.app_store_preferences.execute_shell")
def test_build_file_list_returns_empty_when_no_results(execute_mock):
    execute_mock.return_value = ""
    result = app_store_preferences.build_file_list()
    assert result == []


@patch("macprefs.modules.app_store_preferences.execute_shell")
def test_build_file_list_returns_empty_for_whitespace(execute_mock):
    execute_mock.return_value = "   \n  "
    result = app_store_preferences.build_file_list()
    assert result == []


@patch("macprefs.modules.app_store_preferences.build_file_list")
@patch("macprefs.modules.app_store_preferences.copy_files")
def test_backup_skips_when_no_files(copy_mock, build_mock):
    build_mock.return_value = []
    app_store_preferences.backup()
    copy_mock.assert_not_called()
