import json
import os
import tempfile
from unittest.mock import patch

import config


@patch("config.get_root_dir")
def test_load_user_settings(mock_root_dir):
    with (tempfile.TemporaryDirectory() as tmpdir):
        filename = "user_settings.json"
        filepath = os.path.join(tmpdir, filename)
        tmp_dir = os.path.join(tmpdir)
        mock_root_dir.return_value = str(tmp_dir)
        data = {
            "user_currencies": ["USD", "EUR"],
            "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f)

        settings = config._load_user_settings()

        assert settings == data


@patch("config.get_root_dir")
def test_load_user_settings_invalid_json(mock_root_dir):
    with tempfile.TemporaryDirectory() as tmpdir:
        mock_root_dir.return_value = str(tmpdir)
        filepath = os.path.join(tmpdir, "user_settings.json")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("{невалидный json")

        settings = config._load_user_settings()
        assert settings == {}

@patch("config.get_root_dir")
def test_load_user_settings_invalid_dict(mock_root_dir):
    with tempfile.TemporaryDirectory() as tmpdir:
        mock_root_dir.return_value = str(tmpdir)
        filepath = os.path.join(tmpdir, "user_settings.json")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("[1,2,3]")

        settings = config._load_user_settings()
        assert settings == {}

@patch("config.get_root_dir")
def test_load_user_settings_no_file(mock_root_dir):
    with tempfile.TemporaryDirectory() as tmpdir:
        mock_root_dir.return_value = str(tmpdir)
        # Файл не создаём

        settings = config._load_user_settings()
        assert settings == {}


@patch("config.get_root_dir")
def test_get_user_currencies_and_stocks(mock_root_dir):
    with tempfile.TemporaryDirectory() as tmpdir:
        mock_root_dir.return_value = str(tmpdir)
        data = {
            "user_currencies": ["USD", "EUR"],
            "user_stocks": ["AAPL", "TSLA"]
        }
        with open(os.path.join(tmpdir, "user_settings.json"), "w", encoding="utf-8") as f:
            json.dump(data, f)

        assert config.get_user_currencies() == ["USD", "EUR"]
        assert config.get_user_stocks() == ["AAPL", "TSLA"]


def test_load_user_settings_permission_error(tmp_path, monkeypatch):
    monkeypatch.setattr("config.get_root_dir", lambda: str(tmp_path))
    filepath = tmp_path / "user_settings.json"
    filepath.write_text('{"key": "value"}')

    def mock_open(*args, **kwargs):
        raise PermissionError("Нет прав")
    monkeypatch.setattr("builtins.open", mock_open)

    settings = config._load_user_settings()
    assert settings == {}