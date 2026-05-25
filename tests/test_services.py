from unittest.mock import patch

from services import simple_search, search_by_phone, search_by_person, get_best_cashback_categories, investment_bank


def test_simple_search_by_category(sample_operations):
    result = simple_search(sample_operations, "Супермаркеты")
    assert len(result) == 2


def test_simple_search_by_description(sample_operations):
    result = simple_search(sample_operations, "Магнит")
    assert len(result) == 1
    assert result[0]["Описание"] == "Магнит"


def test_simple_search_case_insensitive(sample_operations):
    result = simple_search(sample_operations, "магнит")
    assert len(result) == 1


def test_simple_search_empty():
    assert simple_search([], "запрос") == []


def test_simple_search_empty_query():
    assert simple_search([{"Категория": "Тест"}], "") == []


def test_simple_search_not_found(sample_operations):
    result = simple_search(sample_operations, "несуществующее")
    assert result == []

def test_simple_search_wrong_query(sample_operations):
    result = simple_search(sample_operations, 111)
    assert result == []


def test_search_by_phone():
    ops = [
        {"Описание": "Я МТС +7 921 11-22-33"},
        {"Описание": "Тинькофф Мобайл +7 995 555-55-55"},
        {"Описание": "Без номера"},
        {"Описание": "89000000000"},
    ]
    result = search_by_phone(ops)
    print(result)
    assert len(result) == 2


def test_search_by_phone_empty():
    assert search_by_phone([]) == []


def test_search_by_person(sample_operations):
    # sample_operations: "Иван П." в Переводах
    result = search_by_person(sample_operations)
    assert len(result) == 1
    assert result[0]["Категория"] == "Переводы"
    assert "Иван П." in result[0]["Описание"]


def test_search_by_person_not_transfer():
    ops = [
        {"Категория": "Супермаркеты", "Описание": "Валерий А."},
    ]
    result = search_by_person(ops)
    assert result == []  # не Переводы


def test_search_by_person_empty():
    assert search_by_person([]) == []


@patch("services.filter_by_date")
@patch("services.filter_valid_operations")
def test_get_best_cashback_categories(mock_filter_valid, mock_filter_by_date, sample_operations):
    mock_filter_valid.return_value = sample_operations
    mock_filter_by_date.return_value = sample_operations

    result = get_best_cashback_categories(sample_operations, 2025, 5)
    # Расходы: -200, -300, -500 → кешбэк: 2+3+5 = 10
    assert isinstance(result, dict)
    assert result["Переводы"] == 2
    assert result["Супермаркеты"] == 4
    assert result["Наличные"] == 5


@patch("services.filter_by_date")
@patch("services.filter_valid_operations")
def test_get_best_cashback_categories_empty(mock_filter_valid, mock_filter_by_date):
    result = get_best_cashback_categories([], 2025, 5)
    assert result == {}


def test_get_best_cashback_categories_invalid_year():
    result = get_best_cashback_categories([{"a": 1}], "не число", 5)
    assert result == {}


def test_get_best_cashback_categories_invalid_month():
    result = get_best_cashback_categories([{"a": 1}], 2025, "не число")
    assert result == {}

@patch("services.filter_by_date")
@patch("services.filter_valid_operations")
def test_get_best_cashback_categories_invalid_date(mock_filter_valid, mock_filter_by_date):
    result = get_best_cashback_categories([{"a": 1}], 2025, 13)  # 13-й месяц
    assert result == {}


@patch("services.filter_by_date")
@patch("services.filter_valid_operations")
def test_investment_bank_limit_50(mock_filter_valid, mock_filter_by_date, operations_for_investment):
    mock_filter_valid.return_value = operations_for_investment
    mock_filter_by_date.return_value = operations_for_investment
    result = investment_bank("2025-05", operations_for_investment, 50)
    assert result == 84.0


@patch("services.filter_by_date")
@patch("services.filter_valid_operations")
def test_investment_bank_limit_10(mock_filter_valid, mock_filter_by_date, operations_for_investment):
    mock_filter_valid.return_value = operations_for_investment
    mock_filter_by_date.return_value = operations_for_investment
    result = investment_bank("2025-05", operations_for_investment, 10)
    assert result == 14.0


@patch("services.filter_by_date")
@patch("services.filter_valid_operations")
def test_investment_bank_limit_100(mock_filter_valid, mock_filter_by_date, operations_for_investment):
    mock_filter_valid.return_value = operations_for_investment
    mock_filter_by_date.return_value = operations_for_investment
    result = investment_bank("2025-05", operations_for_investment, 100)
    assert result == 184.0


def test_investment_bank_empty():
    assert investment_bank("2025-05", [], 10) == 0.0


def test_investment_bank_invalid_month():
    assert investment_bank("не месяц", [], 10) == 0.0


def test_investment_bank_invalid_date(operations_for_investment):
    assert investment_bank("2025-13", operations_for_investment, 15) == 0.0


def test_investment_bank_invalid_limit(operations_for_investment):
    assert investment_bank("2025-12", operations_for_investment, 15) == 0.0