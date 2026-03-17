from io import StringIO
import sys
import logging as log
from unittest.mock import patch, MagicMock

# from macprefs import __main__ as macprefs
from macprefs import utils

# load as module
macprefs = utils.execute_module("macprefs", "macprefs/__main__.py")


@patch("sys.stdout", new_callable=StringIO)
def test_invoke_help(mock_stdout):
    try:
        sys.argv = ["macprefs", "-h"]
        # invoke as script
        utils.execute_module("__main__", "macprefs/__main__.py")
        assert False, "expected SystemExit"
    except SystemExit as e:
        assert_correct_std_out(e, mock_stdout)


@patch("macprefs.invoke_func")
def test_main_invokes_backup(invoke_func_mock):
    sys.argv = ["macprefs", "backup"]
    macprefs.main()
    # pylint: disable=unused-variable
    args, kwargs = invoke_func_mock.call_args
    assert args[0].func == macprefs.backup


@patch("macprefs.invoke_func")
def test_main_invokes_restore(invoke_func_mock):
    sys.argv = ["macprefs", "restore"]
    macprefs.main()
    # pylint: disable=unused-variable
    args, kwargs = invoke_func_mock.call_args
    assert args[0].func == macprefs.restore


def test_invoke_func():
    mock = MagicMock()
    macprefs.invoke_func(mock)
    mock.func.assert_called_once()


@patch("sys.stdout", new_callable=StringIO)
def test_invoke_no_args(mock_stdout):
    try:
        sys.argv = ["macprefs"]
        # invoke as script
        utils.execute_module("__main__", "macprefs/__main__.py")
        assert False, "expected SystemExit"
    except SystemExit as e:
        assert_correct_std_out(e, mock_stdout)


@patch("macprefs.modules.feature_flags.backup")
@patch("macprefs.modules.whitelist_backup.backup")
@patch("macprefs.modules.internet_accounts.backup")
@patch("macprefs.modules.app_store_preferences.backup")
@patch("macprefs.modules.startup_items.backup")
@patch("macprefs.modules.ssh_files.backup")
@patch("macprefs.modules.dotfiles.backup")
@patch("macprefs.modules.shared_file_lists.backup")
@patch("macprefs.modules.system_preferences.backup")
@patch("macprefs.modules.preferences.backup")
# pylint: disable-msg=too-many-arguments
def test_backup(
    system_preferences_mock,
    preferences_mock,
    shared_files_mock,
    dotfiles_mock,
    ssh_mock,
    startup_mock,
    app_store_mock,
    internet_accounts_mock,
    whitelist_mock,
    feature_flags_mock,
):
    macprefs.backup()
    system_preferences_mock.assert_called_once()
    preferences_mock.assert_called_once()
    shared_files_mock.assert_called_once()
    dotfiles_mock.assert_called_once()
    ssh_mock.assert_called_once()
    startup_mock.assert_called_once()
    app_store_mock.assert_called_once()
    internet_accounts_mock.assert_called_once()
    whitelist_mock.assert_called_once()
    feature_flags_mock.assert_called_once()


@patch("macprefs.modules.feature_flags.restore")
@patch("macprefs.modules.whitelist_backup.restore")
@patch("macprefs.modules.internet_accounts.restore")
@patch("macprefs.modules.app_store_preferences.restore")
@patch("macprefs.modules.startup_items.restore")
@patch("macprefs.modules.ssh_files.restore")
@patch("macprefs.modules.dotfiles.restore")
@patch("macprefs.modules.shared_file_lists.restore")
@patch("macprefs.modules.system_preferences.restore")
@patch("macprefs.modules.preferences.restore")
# pylint: disable-msg=too-many-arguments
def test_restore(
    system_preferences_mock,
    preferences_mock,
    shared_files_mock,
    dotfiles_mock,
    ssh_mock,
    startup_mock,
    app_store_mock,
    internet_accounts_mock,
    whitelist_mock,
    feature_flags_mock,
):
    macprefs.restore()
    system_preferences_mock.assert_called_once()
    preferences_mock.assert_called_once()
    shared_files_mock.assert_called_once()
    dotfiles_mock.assert_called_once()
    ssh_mock.assert_called_once()
    startup_mock.assert_called_once()
    app_store_mock.assert_called_once()
    internet_accounts_mock.assert_called_once()
    whitelist_mock.assert_called_once()
    feature_flags_mock.assert_called_once()


def assert_correct_std_out(e, mock_stdout):
    assert e.code == 0
    assert "usage: macprefs" in mock_stdout.getvalue()
    assert "backup preferences" in mock_stdout.getvalue()
    assert "restore preferences" in mock_stdout.getvalue()
    assert "show this help message and exit" in mock_stdout.getvalue()


@patch("macprefs.log.basicConfig")
def test_configure_logging(config_mock):
    macprefs.configure_logging(0)
    config_mock.assert_called_with(format="%(message)s", level=log.INFO)


@patch("macprefs.log.basicConfig")
def test_configure_logging_works_with_verbose(config_mock):
    macprefs.configure_logging(1)
    config_mock.assert_called_with(format="%(message)s", level=log.DEBUG)


@patch("macprefs._run_backup_selector")
def test_backup_with_select(selector_mock):
    macprefs.backup(select=True)
    selector_mock.assert_called_once()


@patch("macprefs.modules.whitelist_backup.backup")
@patch("macprefs.modules.app_settings.backup")
@patch("macprefs.save_whitelist")
@patch("macprefs.interactive.show_backup_selector", return_value=["cursor", ".myapp/"])
@patch("macprefs.interactive.is_interactive_available", return_value=True)
def test_run_backup_selector(interactive_mock, selector_mock, save_mock,
                             app_settings_mock, whitelist_mock):
    macprefs._run_backup_selector()
    app_settings_mock.assert_called_once_with(apps=["cursor"])
    save_mock.assert_called_once()
    whitelist_mock.assert_called_once()


@patch("macprefs.interactive.is_interactive_available", return_value=False)
def test_run_backup_selector_not_interactive(interactive_mock, capsys):
    macprefs._run_backup_selector()
    captured = capsys.readouterr()
    assert "not available" in captured.out


@patch("macprefs.interactive.show_backup_selector", return_value=[])
@patch("macprefs.interactive.is_interactive_available", return_value=True)
def test_run_backup_selector_nothing_selected(interactive_mock, selector_mock, capsys):
    macprefs._run_backup_selector()
    captured = capsys.readouterr()
    assert "No directories selected" in captured.out


@patch("macprefs.touchid.enable")
def test_handle_touchid_enable(enable_mock):
    args = MagicMock()
    args.touchid_action = "enable"
    macprefs._handle_touchid(args)
    enable_mock.assert_called_once()


@patch("macprefs.touchid.disable")
def test_handle_touchid_disable(disable_mock):
    args = MagicMock()
    args.touchid_action = "disable"
    macprefs._handle_touchid(args)
    disable_mock.assert_called_once()


@patch("macprefs.touchid.get_status", return_value="Touch ID is enabled")
def test_handle_touchid_status(status_mock, capsys):
    args = MagicMock()
    args.touchid_action = "status"
    macprefs._handle_touchid(args)
    captured = capsys.readouterr()
    assert "enabled" in captured.out


@patch("macprefs.touchid.interactive_toggle")
def test_handle_touchid_interactive(toggle_mock):
    args = MagicMock()
    args.touchid_action = None
    macprefs._handle_touchid(args)
    toggle_mock.assert_called_once()


@patch("macprefs.interactive.is_interactive_available", return_value=False)
def test_run_interactive_not_available(interactive_mock):
    assert macprefs._run_interactive() is False


@patch("macprefs.interactive.show_main_menu", return_value=None)
@patch("macprefs.interactive.is_interactive_available", return_value=True)
def test_run_interactive_quit(interactive_mock, menu_mock):
    assert macprefs._run_interactive() is True


@patch("macprefs.backup")
@patch("macprefs.interactive.show_main_menu", return_value="backup")
@patch("macprefs.interactive.is_interactive_available", return_value=True)
def test_run_interactive_backup(interactive_mock, menu_mock, backup_mock):
    assert macprefs._run_interactive() is True
    backup_mock.assert_called_once()


@patch("macprefs.restore")
@patch("macprefs.interactive.show_main_menu", return_value="restore")
@patch("macprefs.interactive.is_interactive_available", return_value=True)
def test_run_interactive_restore(interactive_mock, menu_mock, restore_mock):
    assert macprefs._run_interactive() is True
    restore_mock.assert_called_once()


@patch("macprefs.configure")
@patch("macprefs.interactive.show_main_menu", return_value="config")
@patch("macprefs.interactive.is_interactive_available", return_value=True)
def test_run_interactive_config(interactive_mock, menu_mock, configure_mock):
    assert macprefs._run_interactive() is True
    configure_mock.assert_called_once()


@patch("macprefs.touchid.interactive_toggle")
@patch("macprefs.interactive.show_main_menu", return_value="touch_id")
@patch("macprefs.interactive.is_interactive_available", return_value=True)
def test_run_interactive_touchid(interactive_mock, menu_mock, toggle_mock):
    assert macprefs._run_interactive() is True
    toggle_mock.assert_called_once()


def test_invoke_func_backup():
    args = MagicMock()
    args.name = "backup"
    args.t = None
    args.select = False
    macprefs.invoke_func(args)
    args.func.assert_called_once_with(None, select=False)


def test_invoke_func_restore():
    args = MagicMock()
    args.name = "restore"
    args.t = None
    macprefs.invoke_func(args)
    args.func.assert_called_once_with(None)


def test_invoke_func_config():
    args = MagicMock()
    args.name = "config"
    args.backup_dir = "/some/path"
    macprefs.invoke_func(args)
    args.func.assert_called_once_with(backup_dir="/some/path")


def test_invoke_func_touchid():
    args = MagicMock()
    args.name = "touchid"
    macprefs.invoke_func(args)
    args.func.assert_called_once_with(args)


@patch("macprefs.save_config")
def test_configure_sets_backup_dir(save_mock, capsys):
    macprefs.configure(backup_dir="/new/path")
    save_mock.assert_called_once_with({"backup_dir": "/new/path"})
    captured = capsys.readouterr()
    assert "/new/path" in captured.out


@patch("macprefs.get_macprefs_dir", return_value="/default/path")
@patch("macprefs.get_config", return_value={"backup_dir": "/saved/path"})
def test_configure_shows_config(config_mock, dir_mock, capsys):
    macprefs.configure()
    captured = capsys.readouterr()
    assert "from config file" in captured.out


@patch("macprefs.get_macprefs_dir", return_value="/default/path")
@patch("macprefs.get_config", return_value={})
def test_configure_shows_default(config_mock, dir_mock, capsys):
    macprefs.configure()
    captured = capsys.readouterr()
    assert "default" in captured.out


# pylint: disable=pointless-string-statement
""" @pytest.mark.integration
def test_intergration():
    try:
        sys.argv = ['macprefs', 'backup']
        # invoke as script
        utils.execute_module('__main__', 'macprefs')
        assert False, 'expected SystemExit'
    except SystemExit as e:
        assert e.code == 0


@pytest.mark.integration
def test_restore_intergration():
    try:
        sys.argv = ['macprefs', 'restore']
        # invoke as script
        utils.execute_module('__main__', 'macprefs')
        assert False, 'expected SystemExit'
    except SystemExit as e:
        assert e.code == 0 """
