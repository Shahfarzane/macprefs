import json
import os
from os import path
from unittest.mock import patch, mock_open

from macprefs import config

def test_get_macprefs_dir():
    backup_dir = config.get_macprefs_dir()
    assert backup_dir is not None


@patch('macprefs.config.makedirs')
# pylint: disable=unused-argument
def test_get_macprefs_dir_works_with_environ(makedirs_mock):
    os.environ['MACPREFS_BACKUP_DIR'] = 'asdf'
    backup_dir = config.get_macprefs_dir()
    del os.environ['MACPREFS_BACKUP_DIR']
    assert 'asdf' in backup_dir


@patch('macprefs.config.get_config', return_value={})
@patch('macprefs.config.path.exists', return_value=False)
@patch('macprefs.config.makedirs')
def test_get_macprefs_dir_creates_if_not_exists(makedirs_mock, exists_mock, config_mock):
    config.get_macprefs_dir()
    makedirs_mock.assert_called_once()


def test_get_macprefs_dir_default():
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop('MACPREFS_BACKUP_DIR', None)
        with patch('macprefs.config.get_config', return_value={}):
            with patch('macprefs.config.ensure_exists'):
                backup_dir = config.get_macprefs_dir()
                assert backup_dir == config.DEFAULT_BACKUP_DIR


def test_get_macprefs_dir_reads_config_file():
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop('MACPREFS_BACKUP_DIR', None)
        with patch('macprefs.config.get_config', return_value={"backup_dir": "/my/backup"}):
            with patch('macprefs.config.ensure_exists'):
                backup_dir = config.get_macprefs_dir()
                assert backup_dir == "/my/backup"


def test_environ_overrides_config_file():
    os.environ['MACPREFS_BACKUP_DIR'] = '/env/path'
    with patch('macprefs.config.get_config', return_value={"backup_dir": "/config/path"}):
        with patch('macprefs.config.ensure_exists'):
            backup_dir = config.get_macprefs_dir()
            assert backup_dir == '/env/path'
    del os.environ['MACPREFS_BACKUP_DIR']


@patch('macprefs.config.ensure_exists')
def test_save_config(ensure_mock):
    m = mock_open(read_data='{}')
    with patch('macprefs.config.path.exists', return_value=False):
        with patch('builtins.open', m):
            config.save_config({"backup_dir": "/new/path"})
    m.assert_called_with(config.CONFIG_FILE, 'w')


@patch('macprefs.config.path.exists', return_value=True)
def test_get_config_reads_file(exists_mock):
    data = json.dumps({"backup_dir": "/saved/path"})
    with patch('builtins.open', mock_open(read_data=data)):
        result = config.get_config()
        assert result["backup_dir"] == "/saved/path"


@patch('macprefs.config.path.exists', return_value=False)
def test_get_config_returns_empty_when_no_file(exists_mock):
    result = config.get_config()
    assert result == {}


def test_get_preferences_dir():
    assert config.get_preferences_dir() == path.join(
        config.get_home_dir(), 'Library/Preferences/')


def test_get_ssh_backup_dir():
    assert config.get_ssh_backup_dir() == path.join(
        config.get_macprefs_dir(), 'ssh/')


def test_get_ssh_user_dir():
    assert config.get_ssh_user_dir() == path.join(
        config.get_home_dir(), '.ssh/')


def test_get_shared_file_lists_dir():
    path.join(config.get_home_dir(), 'Library/Application Support/com.apple.sharedfilelist/')

def test_get_app_store_preferences_dir():
    assert config.get_app_store_preferences_dir() == path.join(
        config.get_home_dir(), 'Library/Containers/')


def test_get_app_settings_backup_dir():
    assert config.get_app_settings_backup_dir() == path.join(
        config.get_macprefs_dir(), 'app_settings/')


def test_get_whitelist_backup_dir():
    assert config.get_whitelist_backup_dir() == path.join(
        config.get_macprefs_dir(), 'whitelist/')


@patch('macprefs.config.path.exists', return_value=True)
def test_get_whitelist_returns_entries(exists_mock):
    data = json.dumps({"whitelist": {"selected_dirs": [{"path": ".myapp/"}]}})
    with patch('builtins.open', mock_open(read_data=data)):
        result = config.get_whitelist()
        assert len(result) == 1
        assert result[0]["path"] == ".myapp/"


@patch('macprefs.config.path.exists', return_value=False)
def test_get_whitelist_returns_empty_when_no_config(exists_mock):
    result = config.get_whitelist()
    assert result == []


@patch('macprefs.config.ensure_exists')
def test_save_whitelist(ensure_mock):
    m = mock_open(read_data='{}')
    with patch('macprefs.config.path.exists', return_value=False):
        with patch('builtins.open', m):
            config.save_whitelist([{"path": ".myapp/", "label": "My App"}])
    m.assert_called_with(config.CONFIG_FILE, 'w')


def test_get_feature_flags_dir():
    assert config.get_feature_flags_dir() == '/Library/Preferences/FeatureFlags/'


def test_get_feature_flags_backup_dir():
    assert config.get_feature_flags_backup_dir() == path.join(
        config.get_macprefs_dir(), 'feature_flags/')
