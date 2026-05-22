from unittest.mock import patch

import pandas as pd
import pytest
from requests import RequestException, HTTPError, ConnectTimeout

from external_api import get_currency_rates, get_stock_rate


@patch("external_api.requests.get")
def test_convert_currency(mocked_get):
    mocked_get.return_value.status_code = 200
    mocked_get.return_value.json.return_value = [{"date": "2026-05-11", "base": "RUB", "quote": "USD", "rate": 0.01344}]
    assert get_currency_rates(["USD"], "RUB") == [
        {
            "currency": "USD",
            "rate": 74.4
        }
    ]

    mocked_get.return_value.status_code = 200
    mocked_get.return_value.json.return_value = [{"wrong_key": "value"}]
    with pytest.raises(RuntimeError, match="API конвертации валют изменил формат ответа"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.return_value.status_code = 400
    with pytest.raises(HTTPError, match="Неверный запрос к серверу конвертации валют"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.return_value.status_code = 401
    with pytest.raises(HTTPError, match="Ошибка авторизации на сервере конвертации валют"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.return_value.status_code = 404
    with pytest.raises(HTTPError, match="Нет такого адреса у сервера конвертации валют"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.return_value.status_code = 429
    with pytest.raises(HTTPError, match="Слишком много запросов к серверу конвертации валют"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.return_value.status_code = 500
    with pytest.raises(HTTPError, match="Внутренняя ошибка сервера конвертации валют"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.return_value.status_code = 302
    mocked_get.return_value.json.return_value = []
    with pytest.raises(HTTPError, match="Ошибка конвертации валюты: статус 302"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.side_effect = ConnectTimeout("Connection timeout")
    with pytest.raises(ConnectTimeout, match="Превышено время ожидания сервера конвертации валют"):
        get_currency_rates(["USD"], "RUB")

    mocked_get.side_effect = RequestException("Connection failed")
    with pytest.raises(RequestException, match="Ошибка подключения к серверу конвертации валют: Connection failed"):
        get_currency_rates(["USD"], "RUB")


@patch("external_api.yf.Ticker")
def test_get_stock_rate_success(mock_ticker):
    mock_history = pd.DataFrame({"Close": [100.0, 150.12, 149.0]})
    mock_ticker_instance = mock_ticker.return_value
    mock_ticker_instance.history.return_value = mock_history

    assert get_stock_rate("AAPL") == 149.0

@patch("external_api.yf.Ticker")
def test_get_stock_rate_no_data(mock_ticker):
    mock_ticker_instance = mock_ticker.return_value
    mock_ticker_instance.history.return_value = pd.DataFrame({"Close": []})

    assert get_stock_rate("AAPL") is None

@patch("external_api.yf.Ticker")
def test_get_stock_rate_network_error(mock_ticker):
    mock_ticker.side_effect = Exception("Network error")

    assert get_stock_rate("AAPL") is None


@patch("external_api.yf.Ticker")
def test_get_stock_rate_nan_price(mock_ticker):
    mock_history = pd.DataFrame({"Close": [float("nan")]})
    mock_ticker_instance = mock_ticker.return_value
    mock_ticker_instance.history.return_value = mock_history

    assert get_stock_rate("AAPL") is None