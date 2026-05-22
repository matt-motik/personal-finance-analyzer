import json
from unittest.mock import patch

from views import get_greeting, get_cards_info, get_top_transactions, get_currency_rates_for_view, \
    get_stock_prices_for_view, get_expenses_info, get_income_info, get_main_page_json, get_events_json


def test_get_greeting_morning():
    assert get_greeting("2025-05-13 06:00:00") == "Доброе утро"
    assert get_greeting("2025-05-13 11:59:59") == "Доброе утро"


def test_get_greeting_afternoon():
    assert get_greeting("2025-05-13 12:00:00") == "Добрый день"
    assert get_greeting("2025-05-13 17:59:59") == "Добрый день"


def test_get_greeting_evening():
    assert get_greeting("2025-05-13 18:00:00") == "Добрый вечер"
    assert get_greeting("2025-05-13 22:59:59") == "Добрый вечер"


def test_get_greeting_night():
    assert get_greeting("2025-05-13 23:00:00") == "Доброй ночи"
    assert get_greeting("2025-05-13 05:59:59") == "Доброй ночи"
    assert get_greeting("2025-05-13 00:00:00") == "Доброй ночи"


def test_get_cards_info_empty():
    assert get_cards_info([]) == []

def test_get_cards_info(sample_operations):
    result = get_cards_info(sample_operations)
    assert len(result) == 2  # *1540 и *2601
    cards = {card["last_digits"]: card for card in result}
    assert "1540" in cards
    assert cards["1540"]["total_spent"] == 800.0
    assert cards["1540"]["cashback"] == 8.0
    assert cards["2601"]["total_spent"] == 300.0
    assert cards["2601"]["cashback"] == 3.0

def test_get_top_transactions(sample_operations):
    result = get_top_transactions(sample_operations, top_n=3)
    assert len(result) == 3
    assert result[0]["amount"] == 500
    assert result[0]["date"] == "15.06.2025"
    assert result[0]["category"] == "Наличные"
    assert result[1]["amount"] == 400
    assert result[2]["amount"] == 300

def test_get_top_transactions_empty():
    assert get_top_transactions([]) == []


@patch("views.get_user_currencies")
@patch("views.get_currency_rates")
def test_get_currency_rates_for_view(mock_get_rates, mock_get_currencies):
    mock_get_currencies.return_value = ["USD", "EUR"]
    mock_get_rates.return_value = [
        {"currency": "USD", "rate": 74.4},
        {"currency": "EUR", "rate": 86.58},
    ]

    result = get_currency_rates_for_view()
    assert len(result) == 2
    assert result[0] == {"currency": "USD", "rate": 74.4}
    assert result[1] == {"currency": "EUR", "rate": 86.58}
    mock_get_rates.assert_called_once_with(["USD", "EUR"], "RUB")

@patch("views.get_user_currencies")
@patch("views.get_currency_rates")
def test_get_currency_rates_for_view_api_error(mock_get_rates, mock_get_currencies):
    mock_get_currencies.return_value = ["USD"]
    mock_get_rates.side_effect = Exception("API Error")

    result = get_currency_rates_for_view()
    assert result == []

@patch("views.get_stock_rate")
@patch("views.get_user_stocks")
def test_get_stock_prices_for_view(mock_get_stocks, mock_get_rate):
    mock_get_stocks.return_value = ["AAPL", "TSLA"]
    mock_get_rate.side_effect = [150.12, 700.50]

    result = get_stock_prices_for_view()
    assert len(result) == 2
    assert result[0] == {"stock": "AAPL", "price": 150.12}
    assert result[1] == {"stock": "TSLA", "price": 700.50}

@patch("views.get_stock_rate")
@patch("views.get_user_stocks")
def test_get_stock_prices_for_view_api_error(mock_get_stocks, mock_get_rate):
    mock_get_stocks.return_value = ["AAPL", "TSLA"]
    mock_get_rate.side_effect = [Exception("API Error"), 700.50]

    result = get_stock_prices_for_view()
    assert len(result) == 1
    assert result[0]["stock"] == "TSLA"

def test_get_expenses_info(sample_operations):
    result = get_expenses_info(sample_operations)
    assert result["total_amount"] == 1100
    assert len(result["main"]) > 0
    assert len(result["transfers_and_cash"]) > 0

def test_get_expenses_info_with_others(operations_many_categories):
    result = get_expenses_info(operations_many_categories)
    assert len(result["main"]) == 8
    assert result["main"][-1]["category"] == "Остальное"
    assert result["total_amount"] == 2875  # сумма всех abs

def test_get_expenses_info_empty():
    result = get_expenses_info([])
    assert result == {"total_amount": 0, "main": [], "transfers_and_cash": []}


def test_get_income_info_empty():
    result = get_income_info([])
    assert result == {"total_amount": 0, "main": []}

def test_get_income_info(sample_operations):
    result = get_income_info(sample_operations)
    assert result["total_amount"] == 400
    assert len(result["main"]) == 1
    categories = {item["category"] for item in result["main"]}
    assert categories == {"Зарплата"}


@patch("views.get_stock_prices_for_view")
@patch("views.get_currency_rates_for_view")
def test_get_main_page_json( mock_currency, mock_stock, sample_operations,):
    mock_currency.return_value = [{"currency": "USD", "rate": 74.4}]
    mock_stock.return_value = [{"stock": "AAPL", "price": 150.12}]

    result = get_main_page_json(sample_operations, "2025-05-15 12:00:00")
    data = json.loads(result)

    assert "greeting" in data
    assert data["greeting"] == "Добрый день"
    assert len(data["cards"]) == 1
    assert len(data["top_transactions"]) == 2
    assert data["currency_rates"] == [{"currency": "USD", "rate": 74.4}]
    assert data["stock_prices"] == [{"stock": "AAPL", "price": 150.12}]


@patch("views.get_stock_prices_for_view")
@patch("views.get_currency_rates_for_view")
def test_get_main_page_json_invalid_date( mock_currency, mock_stock, sample_operations):
    result = get_main_page_json(sample_operations, "не дата")
    data = json.loads(result)
    assert "error" in data
    assert data["error"] == "Неверный формат даты"


@patch("views.get_stock_prices_for_view")
@patch("views.get_currency_rates_for_view")
def test_get_main_page_json_empty_operations(mock_currency, mock_stock):
    mock_currency.return_value = []
    mock_stock.return_value = []

    result = get_main_page_json([], "2025-05-15 12:00:00")
    data = json.loads(result)

    assert data["cards"] == []
    assert data["top_transactions"] == []
    assert data["currency_rates"] == []
    assert data["stock_prices"] == []


@patch("views.get_stock_prices_for_view")
@patch("views.get_currency_rates_for_view")
def test_get_events_json(mock_currency, mock_stock, sample_operations):
    mock_currency.return_value = [{"currency": "USD", "rate": 74.4}]
    mock_stock.return_value = [{"stock": "AAPL", "price": 150.12}]

    result = get_events_json(sample_operations, "2025-05-15 12:00:00", "M")
    data = json.loads(result)
    print(result)
    assert "expenses" in data
    assert "income" in data
    assert "currency_rates" in data
    assert "stock_prices" in data
    assert data["expenses"]["total_amount"] == 300
    assert data["income"]["total_amount"] == 0


@patch("views.get_stock_prices_for_view")
@patch("views.get_currency_rates_for_view")
def test_get_events_json_invalid_date( mock_currency, mock_stock, sample_operations):
    result = get_events_json(sample_operations, "не дата")
    data = json.loads(result)
    assert "error" in data
    assert data["error"] == "Неверный формат даты"


@patch("views.get_stock_prices_for_view")
@patch("views.get_currency_rates_for_view")
def test_get_events_json_empty_operations(mock_currency, mock_stock):
    mock_currency.return_value = []
    mock_stock.return_value = []

    result = get_events_json([], "2025-05-15 12:00:00")
    data = json.loads(result)

    assert data["expenses"] == {"total_amount": 0, "main": [], "transfers_and_cash": []}
    assert data["income"] == {"total_amount": 0, "main": []}
    assert data["currency_rates"] == []
    assert data["stock_prices"] == []