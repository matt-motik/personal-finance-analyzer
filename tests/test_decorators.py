import json
import os
import tempfile
from datetime import datetime
from unittest.mock import patch

import pandas as pd
import pytest

from decorators import report


def test_report_with_filename(tmp_path):
    filepath = tmp_path / "test_report.json"

    @report(filename=str(filepath))
    def sample() -> pd.DataFrame:
        return pd.DataFrame({"a": [1, 2]})

    result = sample()
    assert os.path.exists(filepath)
    with open(filepath, "r", encoding="utf-8") as f:
        data = f.read()
    parsed = json.loads(data)
    assert parsed == [{"a": 1}, {"a": 2}]
    assert isinstance(result, pd.DataFrame)
    assert result.to_dict(orient="records") == [{"a": 1}, {"a": 2}]


@patch("decorators.get_log_path")
def test_report_without_filename(mock_log_path):
    with (tempfile.TemporaryDirectory() as tmpdir):
        filename = f"report_sample_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"
        filepath = os.path.join(tmpdir, "tmp_log_dir", filename)
        tmp_dir = os.path.join(tmpdir, "tmp_log_dir")
        mock_log_path.return_value = str(tmp_dir)

        @report()
        def sample() -> pd.DataFrame:
            return pd.DataFrame({"a": [1, 2]})

        result = sample()

        assert os.path.exists(filepath)

        with open(filepath, "r", encoding="utf-8") as f:
            data = f.read()
        parsed = json.loads(data)
        assert parsed == [{"a": 1}, {"a": 2}]

        assert isinstance(result, pd.DataFrame)
        assert result.to_dict(orient="records") == [{"a": 1}, {"a": 2}]


def test_report_error(tmp_path):
    filepath = tmp_path / "error.json"

    @report(filename=str(filepath))
    def failing() -> pd.DataFrame:
        raise ValueError("Ошибка")

    with pytest.raises(ValueError, match="Ошибка"):
        failing()

    assert os.path.exists(filepath)
