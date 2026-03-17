import os
import sys
from unittest.mock import patch, MagicMock
from types import ModuleType

from macprefs import interactive


def _mock_term_menu_module(menu_instance):
    """Create a mock simple_term_menu module with a TerminalMenu class."""
    mock_module = ModuleType("simple_term_menu")
    mock_cls = MagicMock(return_value=menu_instance)
    mock_module.TerminalMenu = mock_cls
    return mock_module


@patch("sys.stdin")
def test_is_interactive_available_no_tty(stdin_mock):
    stdin_mock.isatty.return_value = False
    assert interactive.is_interactive_available() is False


@patch("sys.stdin")
def test_is_interactive_available_with_module(stdin_mock):
    stdin_mock.isatty.return_value = True
    assert interactive.is_interactive_available() is True


def test_show_main_menu_quit():
    mock_menu = MagicMock()
    mock_menu.show.return_value = 4  # "Quit" index
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        result = interactive.show_main_menu()
    assert result is None


def test_show_main_menu_backup():
    mock_menu = MagicMock()
    mock_menu.show.return_value = 0  # "Backup" index
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        result = interactive.show_main_menu()
    assert result == "backup"


def test_show_main_menu_touch_id():
    mock_menu = MagicMock()
    mock_menu.show.return_value = 3  # "Touch ID" index
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        result = interactive.show_main_menu()
    assert result == "touch_id"


def test_show_main_menu_none_selected():
    mock_menu = MagicMock()
    mock_menu.show.return_value = None
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        result = interactive.show_main_menu()
    assert result is None


def test_show_backup_selector_selects_entries():
    registry = {"cursor": {}, "claude": {}, "codex": {}}
    mock_menu = MagicMock()
    mock_menu.show.return_value = (0, 1)  # cursor, claude
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        result = interactive.show_backup_selector(registry)
    assert "cursor" in result
    assert "claude" in result


def test_show_backup_selector_none_selected():
    registry = {"cursor": {}}
    mock_menu = MagicMock()
    mock_menu.show.return_value = None
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        result = interactive.show_backup_selector(registry)
    assert result == []


def test_show_backup_selector_single_int():
    registry = {"cursor": {}, "claude": {}}
    mock_menu = MagicMock()
    mock_menu.show.return_value = 0  # single int, not tuple
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        result = interactive.show_backup_selector(registry)
    assert result == ["cursor"]


def test_browse_home_directories_selects():
    mock_menu = MagicMock()
    mock_menu.show.return_value = (0,)
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        with patch("os.listdir", return_value=[".config", ".ssh", "projects"]):
            with patch("os.path.isdir", return_value=True):
                result = interactive.browse_home_directories()
    assert ".config/" in result


def test_browse_home_directories_none_selected():
    mock_menu = MagicMock()
    mock_menu.show.return_value = None
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        with patch("os.listdir", return_value=[".config"]):
            with patch("os.path.isdir", return_value=True):
                result = interactive.browse_home_directories()
    assert result == []


def test_show_main_menu_import_error():
    """When simple_term_menu can't be imported, returns None."""
    saved = sys.modules.get("simple_term_menu")
    sys.modules["simple_term_menu"] = None  # Forces ImportError on `from X import Y`
    try:
        result = interactive.show_main_menu()
        assert result is None
    finally:
        if saved is not None:
            sys.modules["simple_term_menu"] = saved
        else:
            sys.modules.pop("simple_term_menu", None)


def test_show_backup_selector_import_error():
    saved = sys.modules.get("simple_term_menu")
    sys.modules["simple_term_menu"] = None
    try:
        result = interactive.show_backup_selector({"cursor": {}})
        assert result == []
    finally:
        if saved is not None:
            sys.modules["simple_term_menu"] = saved
        else:
            sys.modules.pop("simple_term_menu", None)


def test_browse_home_directories_import_error():
    saved = sys.modules.get("simple_term_menu")
    sys.modules["simple_term_menu"] = None
    try:
        result = interactive.browse_home_directories()
        assert result == []
    finally:
        if saved is not None:
            sys.modules["simple_term_menu"] = saved
        else:
            sys.modules.pop("simple_term_menu", None)


def test_show_backup_selector_with_browse():
    """Selecting [Browse ~/] triggers browse_home_directories."""
    registry = {"cursor": {}}
    mock_menu = MagicMock()
    # Select both cursor (idx 0) and [Browse ~/] (idx 1)
    mock_menu.show.return_value = (0, 1)
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        with patch.object(interactive, "browse_home_directories", return_value=[".config/"]) as browse_mock:
            result = interactive.show_backup_selector(registry)
    assert "cursor" in result
    assert ".config/" in result
    browse_mock.assert_called_once()


def test_browse_home_directories_empty():
    mock_menu = MagicMock()
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        with patch("os.listdir", return_value=[]):
            result = interactive.browse_home_directories()
    assert result == []


def test_browse_home_directories_os_error():
    mock_menu = MagicMock()
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        with patch("os.listdir", side_effect=OSError("denied")):
            result = interactive.browse_home_directories()
    assert result == []


def test_browse_home_directories_skips_system_dirs():
    mock_menu = MagicMock()
    mock_menu.show.return_value = (0,)
    mock_module = _mock_term_menu_module(mock_menu)

    with patch.dict(sys.modules, {"simple_term_menu": mock_module}):
        with patch("os.listdir", return_value=["Library", "Desktop", ".config", "Downloads"]):
            with patch("os.path.isdir", return_value=True):
                result = interactive.browse_home_directories()
    # Library, Desktop, Downloads should be filtered out, only .config remains
    assert result == [".config/"]


def test_universal_excludes_contains_expected():
    assert "node_modules/" in interactive.UNIVERSAL_EXCLUDES
    assert "__pycache__/" in interactive.UNIVERSAL_EXCLUDES
    assert ".git/" in interactive.UNIVERSAL_EXCLUDES
    assert ".DS_Store" in interactive.UNIVERSAL_EXCLUDES
