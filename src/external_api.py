"""Модуль для работы с внешними API."""
import pandas as pd
import requests
from requests import ConnectTimeout
from requests import HTTPError
from requests import RequestException
import yfinance as yf

from logger_creator import create_logger

logger = create_logger(__name__)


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

    logger.info(f"Запрашиваем курсы валют у внешнего сервиса. URL: {url}")

    try:
        response = requests.get(url, headers={}, timeout=10)
        logger.info(f"Ответ получен. status_code = {response.status_code}")
    except ConnectTimeout as err:
        logger.error(f"Таймаут при запросе курсов валют: {err}", exc_info=True)
        raise ConnectTimeout("Превышено время ожидания сервера конвертации валют") from err
    except RequestException as err:
        logger.error(f"Сетевая ошибка при запросе курсов валют: {err}", exc_info=True)
        raise RequestException(f"Ошибка подключения к серверу конвертации валют: {err}") from err

    match response.status_code:
        case 200:
            try:
                data = response.json()
                rates: list[dict[str, str | float]] = [
                    {"currency": item["quote"], "rate": round(1 / float(item["rate"]), 2)} for item in data
                ]
                logger.info(f"Курсы валют успешно получены: {rates}")
                return rates
            except (KeyError, ValueError, TypeError) as err:
                logger.error(f"Неожиданный формат ответа от API валют: {err}", exc_info=True)
                raise RuntimeError("API конвертации валют изменил формат ответа") from err
        case 400:
            logger.error("Ошибка 400: неверный запрос к API валют")
            raise HTTPError("Неверный запрос к серверу конвертации валют", response=response)
        case 401:
            logger.error("Ошибка 401: неавторизованный запрос к API валют")
            raise HTTPError("Ошибка авторизации на сервере конвертации валют", response=response)
        case 404:
            logger.error("Ошибка 404: эндпоинт API валют не найден")
            raise HTTPError("Нет такого адреса у сервера конвертации валют", response=response)
        case 429:
            logger.error("Ошибка 429: превышен лимит запросов к API валют")
            raise HTTPError("Слишком много запросов к серверу конвертации валют", response=response)
        case _ if response.status_code >= 500:
            logger.error(f"Ошибка {response.status_code}: внутренняя ошибка сервера валют")
            raise HTTPError("Внутренняя ошибка сервера конвертации валют", response=response)
        case _:
            logger.error(f"Неизвестная ошибка API валют: статус {response.status_code}")
            raise HTTPError(f"Ошибка конвертации валюты: статус {response.status_code}", response=response)


def get_stock_rate(stock: str) -> float | None:
    """Функция получения курса акций.

    Args:
        stock: имя тикета

    Returns:
        курс

    Example:

        >>> print(get_stock_rate( "AAPL"))
        ... 150.12
    """
    import logging
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    logger.info(f"Запрашиваем курс акции {stock} у внешнего сервиса.")
    try:
        ticker = yf.Ticker(stock)
        hist = ticker.history(period="1d")

        if hist.empty or "Close" not in hist.columns:
            logger.warning(f"Нет данных по тикеру {stock} (пустой ответ)")
            return None

        price = hist["Close"].iloc[-1]

        if pd.isna(price):
            logger.warning(f"Цена для тикера {stock} равна NaN")
            return None

        price = round(float(price), 2)
    except IndexError:
        logger.warning(f"Нет данных закрытия по тикеру {stock}")
        return None
    except Exception as err:
        logger.error(f"Сетевая ошибка при запросе курса акции {stock}: {err}", exc_info=True)
        return None
    logger.info(f"Курс акции {stock} получен: {price}")
    return price
