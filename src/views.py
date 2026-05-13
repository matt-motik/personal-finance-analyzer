"""Модуль для формирования ответов веб-страниц."""

import datetime
import json

import pandas as pd

from config import get_user_currencies
from config import get_user_stocks
from external_api import get_currency_rates
from external_api import get_stock_rate
from logger_creator import create_logger
from utils import filter_by_date, validate_datetime, filter_valid_operations

logger = create_logger(__name__)


def get_greeting(date_str: str) -> str:
    """Возвращает приветствие в зависимости от времени суток.

    Args:
        date_str: Строка с датой и временем в формате 'YYYY-MM-DD HH:MM:SS'.

    Returns:
        Приветствие: 'Доброе утро' / 'Добрый день' / 'Добрый вечер' / 'Доброй ночи'.
    """
    logger.debug(f"Получена строка даты '{date_str}'")
    greeting_str = ""
    if not isinstance(date_str, str):
        logger.warning("'date_str' должна быть строкой формата 'YYYY-MM-DD HH:MM:SS'")
        greeting_str = "Добрый день"
    else:
        time = datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").time()
        if datetime.time(hour=6, minute=0) <= time < datetime.time(hour=12, minute=0):
            greeting_str = "Доброе утро"
        elif datetime.time(hour=12, minute=0) <= time < datetime.time(hour=18, minute=0):
            greeting_str = "Добрый день"
        elif datetime.time(hour=18, minute=0) <= time < datetime.time(hour=23, minute=0):
            greeting_str = "Добрый вечер"
        else:
            greeting_str = "Доброй ночи"
    logger.debug(f"Приветствие: '{greeting_str}'")
    return greeting_str


def get_cards_info(operations: list[dict]) -> list[dict]:
    """Группирует операции по картам и рассчитывает расходы и кешбэк.

    Args:
        operations: Список словарей с данными об операциях.

    Returns:
        Список словарей с ключами:
        - last_digits: последние 4 цифры номера карты
        - total_spent: общая сумма расходов по карте
        - cashback: кешбэк (1 рубль на каждые 100 рублей расходов)
    """
    logger.info("Группируем операции по картам и рассчитывает расходы и кешбэк.")
    if len(operations) == 0:
        logger.info("Нет операций для группировки. Возвращаем []")
        return []
    df = pd.DataFrame(operations)
    expenses = df[df["Сумма операции"] < 0].copy()
    grouped = expenses.groupby("Номер карты")["Сумма операции"].sum().abs()
    cards = list(
        map(
            lambda item: {
                "last_digits": str(item[0]).replace("*", ""),
                "total_spent": round(item[1], 2),
                "cashback": round(item[1] / 100, 2),
            },
            grouped.items(),
        )
    )
    logger.info("Успешно сгруппировано.")
    return cards


def get_top_transactions(operations: list[dict], top_n: int = 5) -> list[dict]:
    """Возвращает топ-N транзакций по сумме платежа.

    Args:
        operations: Список словарей с данными об операциях.
        top_n: Количество возвращаемых транзакций (по умолчанию 5).

    Returns:
        Список словарей с ключами:
        - date: дата операции в формате 'dd.mm.yyyy'
        - amount: сумма операции
        - category: категория операции
        - description: описание операции
    """
    logger.info(f"Ищем топ-{top_n} транзакций по сумме платежа.")
    if len(operations) == 0:
        logger.info("Нет операций. Возвращаем []")
        return []
    df = pd.DataFrame(operations)
    top_df = (
        df.sort_values("Сумма операции", ascending=False)
        .head(top_n)
        .assign(date=lambda x: x["Дата операции"].str[:10])
        .rename(columns={"Сумма операции": "amount", "Категория": "category", "Описание": "description"})[
            ["date", "amount", "category", "description"]
        ]
    )
    transactions = top_df.to_dict(orient="records")
    logger.info("Транзакции найдены, возвращаем.")
    return transactions


def get_currency_rates_for_view() -> list[dict]:
    """Получает текущие курсы валют из настроек пользователя через external_api.

    Returns:
        Список словарей с ключами:
        - currency: код валюты (например, 'USD')
        - rate: курс валюты к рублю (float > 0)

        При ошибке API или отсутствии настроек возвращает пустой список.
    """
    currency_list = get_user_currencies()
    try:
        logger.info("Получаем текущие курсы валют.")
        result = get_currency_rates(currency_list, "RUB")
        return result
    except Exception as e:
        logger.error(f"Не удалось получить курсы валют. {e}", exc_info=True)
        return []


def get_stock_prices_for_view() -> list[dict]:
    """Получает текущие цены акций S&P 500 из настроек пользователя через external_api.

    Returns:
        Список словарей с ключами:
        - stock: тикер акции (например, 'AAPL')
        - price: цена акции (float > 0)

        При ошибке API или отсутствии настроек возвращает пустой список.
    """
    stock_list = get_user_stocks()
    stock_prices = []
    logger.info("Получаем текущие курсы акций.")
    for stock in stock_list:
        try:
            stock_price = {"stock": stock, "price": round(get_stock_rate(stock), 2)}
            stock_prices.append(stock_price)
        except Exception as e:
            logger.error(f"Не удалось получить курс акции {stock} или нет данных по закрытию. {e}", exc_info=True)
    return stock_prices


def get_expenses_info(operations: list[dict]) -> dict:
    """Анализирует расходные операции и группирует по категориям.

    Args:
        operations: Список словарей с данными об операциях.

    Returns:
        Словарь с ключами:
        - total_amount: общая сумма расходов (int)
        - main: список из топ-7 категорий + 'Остальное', отсортированный по убыванию
        - transfers_and_cash: список с категориями 'Наличные' и 'Переводы'
    """
    if len(operations) == 0:
        logger.info("Нет операций для группировки. Возвращаем []")
        return {"total_amount": 0, "main": [], "transfers_and_cash": []}
    df = pd.DataFrame(operations)
    expenses = df[df["Сумма операции"] < 0].copy()
    total_amount = round(abs(expenses["Сумма операции"].sum()))
    grouped = expenses.groupby("Категория")["Сумма операции"].sum().abs()
    categories = list(
        map(
            lambda item: {
                "category": str(item[0]),
                "amount": round(item[1])
            },
            grouped.items(),
        )
    )
    categories_expenses = list(filter(lambda cat: cat["category"] not in ["Наличные", "Переводы"], categories))
    categories_expenses.sort(key=lambda x: x["amount"], reverse=True)
    main_expenses = []
    if len(categories_expenses) > 7:
        main_expenses.extend(categories_expenses[:7])
        other_expenses = {
            "category": "Остальное",
            "amount": round(sum(x["amount"] for x in categories_expenses[7:]))
        }
        main_expenses.append(other_expenses)
    else:
        main_expenses = categories_expenses

    transfers_and_cash_categories = list(filter(lambda cat: cat["category"] in ["Наличные", "Переводы"], categories))
    transfers_and_cash_categories.sort(key=lambda x: x["amount"], reverse=True)

    return {
        "total_amount": total_amount,
        "main": main_expenses,
        "transfers_and_cash": transfers_and_cash_categories
    }


def get_income_info(operations: list[dict]) -> dict:
    """Анализирует операции поступлений и группирует по категориям.

    Args:
        operations: Список словарей с данными об операциях.

    Returns:
        Словарь с ключами:
        - total_amount: общая сумма поступлений (int)
        - main: список категорий поступлений, отсортированный по убыванию
    """
    if len(operations) == 0:
        logger.info("Нет операций для группировки. Возвращаем []")
        return {"total_amount": 0, "main": []}
    if len(operations) == 0:
        logger.info("Нет операций для группировки. Возвращаем []")
        return {"total_amount": 0, "main": [], "transfers_and_cash": []}
    df = pd.DataFrame(operations)
    income = df[df["Сумма операции"] > 0].copy()
    total_amount = round(abs(income["Сумма операции"].sum()))
    grouped = income.groupby("Категория")["Сумма операции"].sum().abs()
    categories = list(
        map(
            lambda item: {
                "category": str(item[0]),
                "amount": round(item[1])
            },
            grouped.items(),
        )
    )
    categories.sort(key=lambda x: x["amount"], reverse=True)

    return {
        "total_amount": total_amount,
        "main": categories,
    }


def get_main_page_json(operations: list[dict], date_str: str) -> str:
    """Формирует JSON-ответ для главной страницы.

    Args:
        operations: Список словарей с данными об операциях.
        date_str: Строка с датой и временем в формате 'YYYY-MM-DD HH:MM:SS'.

    Returns:
        JSON-строка с ключами:
        - greeting: приветствие
        - cards: информация по картам
        - top_transactions: топ-5 транзакций
        - currency_rates: курсы валют
        - stock_prices: цены акций
    """
    if not validate_datetime(date_str):
        logger.warning(f"Невалидная дата: {date_str}")
        return json.dumps({"error": "Неверный формат даты"}, ensure_ascii=False)
    result = {}
    logger.info("Формирует JSON-ответ для главной страницы.")
    valid_operations = filter_valid_operations(operations)
    result["greeting"] = get_greeting(date_str)
    filtered = filter_by_date(valid_operations, date_str)
    result["cards"] = get_cards_info(filtered)
    result["top_transactions"] = get_top_transactions(filtered)
    result["currency_rates"] = get_currency_rates_for_view()
    result["stock_prices"] = get_stock_prices_for_view()
    logger.info("Ответ для главной страницы сформирован.")
    return json.dumps(result, ensure_ascii=False, indent=4)


def get_events_json(operations: list[dict], date_str: str, period: str = "M") -> str:
    """Формирует JSON-ответ для страницы событий.

    Args:
        operations: Список словарей с данными об операциях.
        date_str: Строка с датой и временем в формате 'YYYY-MM-DD HH:MM:SS'.
        period: Период группировки ('W' — неделя, 'M' — месяц, 'Y' — год, 'ALL' — все данные).
            По умолчанию 'M'.

    Returns:
        JSON-строка с ключами:
        - expenses: информация о расходах
        - income: информация о поступлениях
        - currency_rates: курсы валют
        - stock_prices: цены акций
    """
    if not validate_datetime(date_str):
        logger.warning(f"Невалидная дата: {date_str}")
        return json.dumps({"error": "Неверный формат даты"}, ensure_ascii=False)
    result = {}
    logger.info("Формирует JSON-ответ для страницы событий.")
    valid_operations = filter_valid_operations(operations)
    filtered = filter_by_date(valid_operations, date_str, period)
    result["expenses"] = get_expenses_info(filtered)
    result["income"] = get_income_info(filtered)
    result["currency_rates"] = get_currency_rates_for_view()
    result["stock_prices"] = get_stock_prices_for_view()
    logger.info("Ответ для страницы событий сформирован.")
    return json.dumps(result, ensure_ascii=False, indent=4)
