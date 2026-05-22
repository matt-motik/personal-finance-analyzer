from unittest.mock import patch
import pandas as pd
from reports import spending_by_category, spending_by_weekday, spending_by_workday


@patch("decorators.get_log_path")
def test_spending_by_category(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_category(sample_dataframe, "Супермаркеты", "2025-06-15 12:00:00")
    assert len(result) == 2
    json_files = list(tmp_path.glob("report_*.json"))
    assert len(json_files) == 1


@patch("decorators.get_log_path")
def test_spending_by_category_not_dataframe(mock_log_path, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_category("не датафрейм", "Супермаркеты")
    assert len(result) == 0
    assert list(result.columns) == ["date", "amount", "category", "description"]

@patch("decorators.get_log_path")
def test_spending_by_category_empty_dataframe(mock_log_path, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_category(pd.DataFrame(), "Супермаркеты")
    assert len(result) == 0
    assert list(result.columns) == ["date", "amount", "category", "description"]

@patch("decorators.get_log_path")
def test_spending_by_category_invalid_category(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_category(sample_dataframe, 123)  # не строка
    assert len(result) == 0


@patch("decorators.get_log_path")
def test_spending_by_category_empty_category(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_category(sample_dataframe, "")
    assert len(result) == 0


@patch("decorators.get_log_path")
def test_spending_by_category_invalid_date(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_category(sample_dataframe, "Супермаркеты", "не дата")
    assert len(result) >= 0


@patch("decorators.get_log_path")
def test_spending_by_weekday(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_weekday(sample_dataframe, "2025-06-15 12:00:00")
    assert "weekday" in result.columns


@patch("decorators.get_log_path")
def test_spending_by_weekday_not_dataframe(mock_log_path, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_weekday("не датафрейм")
    assert len(result) == 0
    assert list(result.columns) == ["weekday", "average_spending"]


@patch("decorators.get_log_path")
def test_spending_by_weekday_empty_dataframe(mock_log_path, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_weekday(pd.DataFrame())
    assert len(result) == 0
    assert list(result.columns) == ["weekday", "average_spending"]


@patch("decorators.get_log_path")
def test_spending_by_weekday_invalid_date(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_weekday(sample_dataframe, "не дата")
    assert "weekday" in result.columns


@patch("decorators.get_log_path")
def test_spending_by_workday(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_workday(sample_dataframe, "2025-06-15 12:00:00")
    assert "day_type" in result.columns
    assert len(result) == 2  # Рабочий и Выходной


@patch("decorators.get_log_path")
def test_spending_by_workday_not_dataframe(mock_log_path, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_workday("не датафрейм")
    assert len(result) == 0
    assert list(result.columns) == ["day_type", "average_spending"]


@patch("decorators.get_log_path")
def test_spending_by_workday_empty_dataframe(mock_log_path, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_workday(pd.DataFrame())
    assert len(result) == 0
    assert list(result.columns) == ["day_type", "average_spending"]


@patch("decorators.get_log_path")
def test_spending_by_workday_invalid_date(mock_log_path, sample_dataframe, tmp_path):
    mock_log_path.return_value = str(tmp_path)
    result = spending_by_workday(sample_dataframe, "не дата")
    assert "day_type" in result.columns