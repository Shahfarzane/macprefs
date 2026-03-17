from unittest.mock import patch

from macprefs.config import get_feature_flags_dir, get_feature_flags_backup_dir
from macprefs.modules import feature_flags


@patch("macprefs.modules.feature_flags.copy_dir")
def test_backup(copy_dir_mock):
    feature_flags.backup()
    if copy_dir_mock.called:
        copy_dir_mock.assert_called_with(
            get_feature_flags_dir(), get_feature_flags_backup_dir(), with_sudo=True
        )


@patch("macprefs.modules.feature_flags.exists")
@patch("macprefs.modules.feature_flags.copy_dir")
def test_backup_skips_when_no_dir(copy_dir_mock, exists_mock):
    exists_mock.return_value = False
    feature_flags.backup()
    copy_dir_mock.assert_not_called()


@patch("macprefs.modules.feature_flags.ensure_dir_owned_by_user")
@patch("macprefs.modules.feature_flags.copy_dir")
def test_restore(copy_dir_mock, ensure_mock):
    dest = get_feature_flags_dir()
    feature_flags.restore()
    if copy_dir_mock.called:
        copy_dir_mock.assert_called_with(
            get_feature_flags_backup_dir(), dest, with_sudo=True
        )
        ensure_mock.assert_called_with(dest, "root:wheel", "644")


@patch("macprefs.modules.feature_flags.exists")
@patch("macprefs.modules.feature_flags.copy_dir")
def test_restore_skips_when_no_backup(copy_dir_mock, exists_mock):
    exists_mock.return_value = False
    feature_flags.restore()
    copy_dir_mock.assert_not_called()
