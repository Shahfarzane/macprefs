import os
import tempfile
from unittest.mock import patch, call, MagicMock

from macprefs import touchid


@patch("macprefs.touchid.execute_shell", return_value="Touch ID sensor")
@patch("shutil.which", return_value="/usr/bin/bioutil")
def test_supports_touchid_with_bioutil(which_mock, exec_mock):
    assert touchid.supports_touchid() is True


@patch("macprefs.touchid.execute_shell", return_value="no match")
@patch("shutil.which", return_value="/usr/bin/bioutil")
@patch("platform.machine", return_value="arm64")
def test_supports_touchid_arm64_fallback(machine_mock, which_mock, exec_mock):
    assert touchid.supports_touchid() is True


@patch("macprefs.touchid.execute_shell", return_value="no match")
@patch("shutil.which", return_value="/usr/bin/bioutil")
@patch("platform.machine", return_value="x86_64")
def test_no_touchid_on_old_intel(machine_mock, which_mock, exec_mock):
    assert touchid.supports_touchid() is False


@patch("builtins.open", create=True)
@patch("os.path.exists")
def test_is_touchid_configured_sudo_local(exists_mock, open_mock):
    exists_mock.return_value = True
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.read.return_value = "# comment\nauth       sufficient     pam_tid.so\n"
    assert touchid.is_touchid_configured() is True


@patch("builtins.open", create=True)
@patch("os.path.exists", return_value=False)
def test_is_touchid_not_configured(exists_mock, open_mock):
    assert touchid.is_touchid_configured() is False


def test_get_status_enabled():
    with patch.object(touchid, "is_touchid_configured", return_value=True):
        assert "enabled" in touchid.get_status()


def test_get_status_disabled():
    with patch.object(touchid, "is_touchid_configured", return_value=False):
        assert "not configured" in touchid.get_status()


@patch.object(touchid, "is_touchid_configured", return_value=True)
def test_enable_already_enabled(mock_configured):
    assert touchid.enable() is True


@patch.object(touchid, "_write_via_sudo", return_value=True)
@patch.object(touchid, "_is_sonoma_or_later", return_value=True)
@patch.object(touchid, "is_touchid_configured", return_value=False)
@patch("os.path.exists", return_value=False)
def test_enable_sonoma_creates_sudo_local(exists_mock, configured_mock, sonoma_mock, write_mock):
    assert touchid.enable() is True
    write_mock.assert_called_once()
    args = write_mock.call_args[0]
    assert "pam_tid.so" in args[0]
    assert args[1] == touchid.PAM_SUDO_LOCAL_FILE


@patch.object(touchid, "_write_via_sudo", return_value=True)
@patch.object(touchid, "_is_sonoma_or_later", return_value=False)
@patch.object(touchid, "is_touchid_configured", return_value=False)
@patch("builtins.open", create=True)
@patch("os.path.exists", return_value=True)
def test_enable_legacy(exists_mock, open_mock, configured_mock, sonoma_mock, write_mock):
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.readlines.return_value = [
        "# sudo PAM config\n",
        "auth       sufficient     pam_smartcard.so\n",
    ]
    assert touchid.enable() is True
    write_mock.assert_called_once()
    content = write_mock.call_args[0][0]
    assert "pam_tid.so" in content


@patch.object(touchid, "is_touchid_configured", return_value=True)
def test_disable_not_configured(mock_configured):
    mock_configured.return_value = False
    assert touchid.disable() is True


@patch.object(touchid, "_write_via_sudo", return_value=True)
@patch.object(touchid, "is_touchid_configured", return_value=True)
@patch("builtins.open", create=True)
@patch("os.path.exists", return_value=True)
def test_disable_removes_from_sudo_local(exists_mock, open_mock, configured_mock, write_mock):
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.readlines.return_value = [
        "# comment\n",
        "auth       sufficient     pam_tid.so\n",
    ]
    open_mock.return_value.read.return_value = "# no pam_tid here\n"
    assert touchid.disable() is True


@patch("builtins.input", return_value="y")
@patch.object(touchid, "enable", return_value=True)
@patch.object(touchid, "is_touchid_configured", return_value=False)
def test_interactive_toggle_enable(configured_mock, enable_mock, input_mock):
    touchid.interactive_toggle()
    enable_mock.assert_called_once()


@patch("builtins.input", return_value="y")
@patch.object(touchid, "disable", return_value=True)
@patch.object(touchid, "is_touchid_configured", return_value=True)
def test_interactive_toggle_disable(configured_mock, disable_mock, input_mock):
    touchid.interactive_toggle()
    disable_mock.assert_called_once()


@patch("builtins.input", return_value="n")
@patch.object(touchid, "enable")
@patch.object(touchid, "is_touchid_configured", return_value=False)
def test_interactive_toggle_decline(configured_mock, enable_mock, input_mock):
    touchid.interactive_toggle()
    enable_mock.assert_not_called()


@patch("builtins.input", return_value="y")
@patch.object(touchid, "enable", return_value=False)
@patch.object(touchid, "is_touchid_configured", return_value=False)
def test_interactive_toggle_enable_fails(configured_mock, enable_mock, input_mock, capsys):
    touchid.interactive_toggle()
    captured = capsys.readouterr()
    assert "Failed to enable" in captured.out


@patch("builtins.input", return_value="y")
@patch.object(touchid, "disable", return_value=False)
@patch.object(touchid, "is_touchid_configured", return_value=True)
def test_interactive_toggle_disable_fails(configured_mock, disable_mock, input_mock, capsys):
    touchid.interactive_toggle()
    captured = capsys.readouterr()
    assert "Failed to disable" in captured.out


@patch("builtins.open", create=True)
@patch("os.path.exists")
def test_is_sonoma_or_later_true(exists_mock, open_mock):
    exists_mock.return_value = True
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.read.return_value = "# includes sudo_local\n"
    assert touchid._is_sonoma_or_later() is True


@patch("os.path.exists", return_value=False)
def test_is_sonoma_or_later_no_file(exists_mock):
    assert touchid._is_sonoma_or_later() is False


@patch("builtins.open", side_effect=PermissionError("denied"))
@patch("os.path.exists", return_value=True)
def test_is_sonoma_or_later_permission_error(exists_mock, open_mock):
    assert touchid._is_sonoma_or_later() is False


@patch("builtins.open", create=True)
@patch("os.path.exists")
def test_is_touchid_configured_sudo_file_fallback(exists_mock, open_mock):
    # sudo_local exists but doesn't have pam_tid, sudo does
    call_count = [0]
    def exists_side_effect(path):
        return True
    exists_mock.side_effect = exists_side_effect

    read_values = ["# no tid here\n", "# has pam_tid.so\n"]
    read_idx = [0]
    def read_side_effect():
        val = read_values[read_idx[0]]
        read_idx[0] += 1
        return val

    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.read.side_effect = read_side_effect
    assert touchid.is_touchid_configured() is True


@patch("builtins.open", side_effect=IOError("denied"))
@patch("os.path.exists", return_value=True)
def test_is_touchid_configured_io_error(exists_mock, open_mock):
    assert touchid.is_touchid_configured() is False


@patch("macprefs.touchid.execute_shell")
@patch("os.path.exists", return_value=False)
@patch("os.close")
@patch("os.write")
@patch("tempfile.mkstemp", return_value=(5, "/tmp/macprefs_pam_test"))
def test_write_via_sudo_success(mkstemp_mock, write_mock, close_mock, exists_mock, exec_mock):
    result = touchid._write_via_sudo("test content", "/etc/pam.d/sudo_local")
    assert result is True
    exec_mock.assert_any_call(["sudo", "mv", "/tmp/macprefs_pam_test", "/etc/pam.d/sudo_local"])
    exec_mock.assert_any_call(["sudo", "chmod", "444", "/etc/pam.d/sudo_local"])
    exec_mock.assert_any_call(["sudo", "chown", "root:wheel", "/etc/pam.d/sudo_local"])


@patch("os.unlink")
@patch("os.path.exists", return_value=True)
@patch("os.close")
@patch("os.write", side_effect=Exception("write failed"))
@patch("tempfile.mkstemp", return_value=(5, "/tmp/macprefs_pam_test"))
def test_write_via_sudo_failure(mkstemp_mock, write_mock, close_mock, exists_mock, unlink_mock):
    result = touchid._write_via_sudo("test content", "/etc/pam.d/sudo_local")
    assert result is False
    unlink_mock.assert_called_once_with("/tmp/macprefs_pam_test")


@patch.object(touchid, "_write_via_sudo", return_value=True)
@patch.object(touchid, "_is_sonoma_or_later", return_value=True)
@patch.object(touchid, "is_touchid_configured", return_value=False)
@patch("builtins.open", create=True)
@patch("os.path.exists", return_value=True)
def test_enable_sonoma_appends_to_existing(exists_mock, open_mock, configured_mock,
                                            sonoma_mock, write_mock):
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.read.return_value = "# existing content\n"
    assert touchid.enable() is True
    content = write_mock.call_args[0][0]
    assert "existing content" in content
    assert "pam_tid.so" in content


@patch.object(touchid, "_is_sonoma_or_later", return_value=False)
@patch.object(touchid, "is_touchid_configured", return_value=False)
@patch("os.path.exists", return_value=False)
def test_enable_legacy_no_sudo_file(exists_mock, configured_mock, sonoma_mock):
    assert touchid.enable() is False


@patch.object(touchid, "_write_via_sudo", return_value=True)
@patch.object(touchid, "_is_sonoma_or_later", return_value=False)
@patch.object(touchid, "is_touchid_configured", return_value=False)
@patch("builtins.open", create=True)
@patch("os.path.exists", return_value=True)
def test_enable_legacy_all_comments(exists_mock, open_mock, configured_mock, sonoma_mock, write_mock):
    """When the file has only comments, the tid line should be appended."""
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.readlines.return_value = ["# comment only\n"]
    assert touchid.enable() is True
    content = write_mock.call_args[0][0]
    assert "pam_tid.so" in content


@patch.object(touchid, "_write_via_sudo", return_value=False)
@patch.object(touchid, "is_touchid_configured", return_value=True)
@patch("builtins.open", create=True)
@patch("os.path.exists", return_value=True)
def test_disable_write_failure(exists_mock, open_mock, configured_mock, write_mock):
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.readlines.return_value = [
        "auth       sufficient     pam_tid.so\n",
    ]
    open_mock.return_value.read.return_value = "# no tid\n"
    assert touchid.disable() is False


@patch.object(touchid, "_write_via_sudo", return_value=True)
@patch.object(touchid, "is_touchid_configured", return_value=True)
@patch("builtins.open", create=True)
@patch("os.path.exists", return_value=True)
def test_disable_removes_from_both_files(exists_mock, open_mock, configured_mock, write_mock):
    open_mock.return_value.__enter__ = lambda s: s
    open_mock.return_value.__exit__ = MagicMock(return_value=False)
    open_mock.return_value.readlines.return_value = [
        "auth       sufficient     pam_tid.so\n",
    ]
    open_mock.return_value.read.return_value = "auth       sufficient     pam_tid.so\n"
    assert touchid.disable() is True
    assert write_mock.call_count == 2


@patch.object(touchid, "is_touchid_configured", return_value=True)
@patch("builtins.open", side_effect=IOError("denied"))
@patch("os.path.exists", return_value=True)
def test_disable_io_error(exists_mock, open_mock, configured_mock):
    assert touchid.disable() is False


@patch("macprefs.touchid.execute_shell", side_effect=Exception("bioutil failed"))
@patch("shutil.which", return_value="/usr/bin/bioutil")
@patch("platform.machine", return_value="x86_64")
def test_supports_touchid_bioutil_exception(machine_mock, which_mock, exec_mock):
    assert touchid.supports_touchid() is False
