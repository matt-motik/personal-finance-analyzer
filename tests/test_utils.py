from unittest.mock import patch

import pandas as pd
import pytest

from utils import get_operations_excel, validate_datetime, validate_int, get_last_day_of_month, filter_valid_operations, \
    convert_timestamps_to_str, filter_by_date


def test_get_operations_excel(tmp_path):
    df = pd.DataFrame({"Дата операции": ["01.01.2025 12:00:00"], "Сумма операции": [100]})
    filepath = tmp_path / "test.xlsx"
    df.to_excel(filepath, index=False)

    with patch("utils.get_data_dir", return_value=str(tmp_path)):
        result = get_operations_excel("test.xlsx")
        assert len(result) == 1
        assert result[0]["Сумма операции"] == 100


def test_get_operations_excel_empty(tmp_path):
    filepath = tmp_path / "test.xlsx"
    filepath.write_text("")

    with patch("utils.get_data_dir", return_value=str(tmp_path)):
        result = get_operations_excel("test.xlsx")
        assert result == []


def test_get_operations_excel_no_file(tmp_path):
    with patch("utils.get_data_dir", return_value=str(tmp_path)):
        result = get_operations_excel("")
        assert result == []


def test_validate_datetime_valid():
    assert validate_datetime("2025-05-13 12:30:00") is True


def test_validate_datetime_invalid():
    assert validate_datetime([0, 1, 2]) is False
    assert validate_datetime("не дата") is False


def test_validate_int_valid():
    assert validate_int("5", 1, 12) is True
    assert validate_int("1", 1, 12) is True
    assert validate_int("12", 1, 12) is True


def test_validate_int_below_min():
    assert validate_int("0", 1, 12) is False


def test_validate_int_above_max():
    assert validate_int("13", 1, 12) is False


def test_validate_int_not_number():
    assert validate_int("abc") is False
    assert validate_int("12.5") is False
    assert validate_int("") is False
    assert validate_int(None) is False
    assert validate_int("-5") is False


def test_get_last_day_of_month_february():
    assert get_last_day_of_month(2024, 2) == "2024-02-29"
    assert get_last_day_of_month(2025, 2) == "2025-02-28"


def test_filter_valid_operations(sample_operations):
    result = filter_valid_operations(sample_operations)
    assert len(result) == 4  # все кроме FAILED
    statuses = [op["Статус"] for op in result]
    assert "FAILED" not in statuses


def test_convert_timestamps_to_str(sample_dataframe):
    sample_dataframe["Дата операции"] = pd.to_datetime(
        sample_dataframe["Дата операции"], format="%d.%m.%Y %H:%M:%S"
    )
    sample_dataframe["Дата платежа"] = pd.to_datetime(
        sample_dataframe["Дата платежа"], format="%d.%m.%Y"
    )
    result = convert_timestamps_to_str(sample_dataframe)
    assert isinstance(result["Дата операции"].iloc[0], str)
    assert isinstance(result["Дата платежа"].iloc[0], str)
    assert ".2025" in result["Дата операции"].iloc[0]


def test_filter_by_date_month(sample_operations):
    result = filter_by_date(sample_operations, "2025-05-31 23:59:59", "M")
    assert len(result) == 3  # 01.05, 15.05, 20.05
    dates = [op["Дата операции"] for op in result]
    assert "01.05.2025 12:00:00" in dates
    assert "01.06.2025 12:00:00" not in dates


def test_filter_by_date_week(sample_operations):
    result = filter_by_date(sample_operations, "2025-05-15 23:59:59", "W")
    assert len(result) == 1


def test_filter_by_date_all(sample_operations):
    result = filter_by_date(sample_operations, "2025-05-31 23:59:59", "ALL")
    assert len(result) == 3


def test_filter_by_date_year(sample_operations):
    result = filter_by_date(sample_operations, "2025-06-15 23:59:59", "Y")
    assert len(result) == 5
