"""Модуль для работы с внешними API."""

import requests
from requests import RequestException
import yfinance as yf

# https://api.frankfurter.dev/v2/rates?base=RUB&quotes=USD,EUR
res = [
    {"date": "2026-05-11", "base": "RUB", "quote": "EUR", "rate": 0.01142},
    {"date": "2026-05-11", "base": "RUB", "quote": "USD", "rate": 0.01344},
]


def get_currency_rates(from_currency: list[str], to_currency: str = "RUB") -> list[dict[str, str | float]]:
    """Функция получения курса валют.

    Args:
        from_currency: из какой валюты
        to_currency: в какую валюту (по умолчанию 'RUB')

    Returns:
        список словарей с курсом

    Example:

        >>> print(get_currency_rates( ["USD","EUR"], "RUB"))
        ... [
                {
                    "currency": "EUR",
                    "rate": 87.26
                },
                {
                    "currency": "USD",
                    "rate": 74.18
                }
            ]
    """

    url = f"https://api.frankfurter.dev/v2/rates?base={to_currency}&quotes={','.join(from_currency)}"

    payload: dict[str, str | dict | float | bool] = {}
    headers = {}

    try:
        response = requests.get(url, headers=headers, data=payload)
    except RequestException as err:
        raise RequestException(f"Ошибка запроса: {err}")

    match response.status_code:
        case 200:
            data = response.json()
            try:
                rates: list[dict[str, str | float]] = []
                for d in data:
                    rate: dict[str, str | float] = {"currency": d["quote"], "rate": round(1 / float(d["rate"]), 2)}
                    rates.append(rate)
                return rates
            except KeyError as err:
                raise RuntimeError("Ошибка: API изменил формат ответа") from err
        case 400:
            raise RuntimeError("Ошибка запроса на сервер конвертации валюты")
        case 401:
            raise RuntimeError("Ошибка авторизации на сервере конвертации валюты")
        case 404:
            raise RuntimeError("Нет такого адреса у конвертации валюты")
        case 429:
            raise RuntimeError("Слишком много запросов к серверу конвертации валюты")
        case _:
            if response.status_code >= 500:
                raise RuntimeError("Внутрення ошибка сервера конвертации валюты")
            else:
                raise RuntimeError(f"Ошибка конвертации валюты: статус {response.status_code}")


def get_stock_rate(stock: str) -> float:
    """Функция получения курса акций.

    Args:
        stock: имя тикета

    Returns:
        курс

    Example:

        >>> print(get_stock_rate( "AAPL"))
        ... 150.12
    """
    ticker = yf.Ticker(stock)
    price = ticker.history(period="1d")["Close"].iloc[-1]
    return price
