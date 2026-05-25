"""Модуль для реализации сервисов."""

import re
from typing import cast

import pandas as pd

from logger_creator import create_logger
from utils import convert_timestamps_to_str
from utils import filter_by_date
from utils import filter_valid_operations
from utils import get_last_day_of_month
from utils import validate_datetime

logger = create_logger(__name__)


def simple_search(operations: list[dict], query: str) -> list[dict]:
    """Ищет транзакции по подстроке в описании или категории.

    Поиск нечувствителен к регистру.

    Args:
        operations: Список словарей с данными об операциях.
        query: Строка для поиска.

    Returns:
        Список операций, содержащих запрос в описании или категории.

    Example:
        >>> result = simple_search(operations, "лента")
    """
    if len(operations) == 0:
        logger.info("Нет операций для поиска. Возвращаем [].")
        return []
    if not isinstance(query, str):
        logger.error("Параметр запроса должен быть строкой. Возвращаем [].")
        return []
    if query.strip() == "":
        logger.warning("Параметр запроса должен быть строкой отличной от пробелов. Возвращаем [].")
        return []
    query_lower = query.lower().strip()

    logger.info(f"Выполняем поиск по строке '{query_lower}'.")
    result = list(
        filter(
            lambda op: query_lower in str(op.get("Категория", "")).lower()
            or query_lower in str(op.get("Описание", "")).lower(),
            operations,
        )
    )

    df = pd.DataFrame(result)
    df = convert_timestamps_to_str(df)
    result = df.to_dict(orient="records")

    logger.info(f"Найдено: {len(result)}.")
    return cast(list[dict], result)


def search_by_phone(operations: list[dict]) -> list[dict]:
    """Ищет транзакции, содержащие мобильные номера в описании.

    Номера могут быть в форматах:
    - +7 (900) 000-00-00
    - 89000000000
    - +7 900 000-00-00

    Args:
        operations: Список словарей с данными об операциях.

    Returns:
        Список операций, в описании которых найден мобильный номер.

    Example:
        >>> result = search_by_phone(operations)
    """
    if len(operations) == 0:
        logger.info("Нет операций для поиска. Возвращаем [].")
        return []

    phone_pattern = re.compile(r"(\+7|8)[\s\-\(]*\d{3}[\s\-\)]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}")
    logger.info("Выполняем поиск транзакций, содержащих мобильные номера в описании.")
    result = list(filter(lambda op: bool(phone_pattern.search(str(op.get("Описание", "")))), operations))

    df = pd.DataFrame(result)
    df = convert_timestamps_to_str(df)
    result = df.to_dict(orient="records")
    logger.info(f"Найдено: {len(result)}.")
    return cast(list[dict], result)


def search_by_person(operations: list[dict]) -> list[dict]:
    """Ищет транзакции переводов физическим лицам.

    Категория транзакции — «Переводы», в описании есть имя и первая буква фамилии с точкой
    (например, «Валерий А.», «Сергей З.»).

    Args:
        operations: Список словарей с данными об операциях.

    Returns:
        Список операций переводов физлицам.

    Example:
        >>> result = search_by_person(operations)
    """
    if len(operations) == 0:
        logger.info("Нет операций для поиска. Возвращаем [].")
        return []

    person_pattern = re.compile(r"[А-Я][а-я]+\s[А-Я]\.")
    logger.info("Выполняем поиск транзакций переводов физическим лицам.")
    result = list(
        filter(
            lambda op: op.get("Категория", "").lower() == "переводы"
            and bool(person_pattern.search(str(op.get("Описание", "")))),
            operations,
        )
    )

    df = pd.DataFrame(result)
    df = convert_timestamps_to_str(df)
    result = df.to_dict(orient="records")
    logger.info(f"Найдено: {len(result)}.")
    return cast(list[dict], result)


def get_best_cashback_categories(operations: list[dict], year: int, month: int) -> dict[str, float]:
    """Анализирует выгодные категории для повышенного кешбэка за указанный месяц.

    Args:
        operations: Список словарей с данными об операциях.
        year: Год для анализа.
        month: Месяц для анализа (1–12).

    Returns:
        Словарь категорий с суммой возможного кешбэка.

    Example:
        >>> result = get_best_cashback_categories(operations, 2025, 5)
        {"Супермаркеты": 2516.30, "Фастфуд": 979.67, "Транспорт": 500.0}
    """
    if len(operations) == 0:
        logger.info("Нет операций для группировки. Возвращаем {}")
        return {}
    if not isinstance(year, int):
        logger.error("year должен быть числом. Возвращаем {}")
        return {}
    if not isinstance(month, int):
        logger.error("month должен быть числом. Возвращаем {}")
        return {}
    date_str = ""
    try:
        date_str = get_last_day_of_month(year, month)
    except ValueError:
        logger.error("year, month должны быть указаны корректно.")
        return {}
    logger.info("Вычисляем выгодные категории для повышенного кешбэка за указанный месяц.")
    valid_operations = filter_valid_operations(operations)
    filtered = filter_by_date(valid_operations, date_str, period="M")
    df = pd.DataFrame.from_records(filtered)
    categories = cast(
        dict[str, float],
        dict(
            df[df["Сумма операции"] < 0]
            .assign(cashback=lambda x: x["Сумма операции"].abs() // 100)
            .groupby("Категория")["cashback"]
            .sum()
            .sort_values(ascending=False)
            .round()
            .items()
        ),
    )
    logger.info("Результат вычислен успешно.")
    return categories


def investment_bank(month: str, operations: list[dict], limit: int) -> float:
    """Рассчитывает сумму, отложенную в «Инвесткопилку» за указанный месяц.

    Траты округляются до ближайшего значения, кратного limit (10, 50 или 100 ₽).
    Разница между фактической суммой и округлённой попадает в копилку.

    Args:
        month: Месяц в формате 'YYYY-MM'.
        operations: Список словарей с данными об операциях.
        limit: Порог округления (10, 50 или 100).

    Returns:
        Сумма, которую удалось бы отложить.

    Example:
        >>> result = investment_bank("2025-05", operations, 50)
        1234.5
    """
    if len(operations) == 0:
        logger.info("Нет операций для группировки. Возвращаем 0.")
        return 0
    if not validate_datetime(month, "%Y-%m"):
        logger.error("'month' должен быть стройкой даты 'YYYY-MM'. Возвращаем 0.")
        return 0
    if limit not in [10, 50, 100]:
        logger.error("'limit' должен быть числом 10, 50, 100. Возвращаем 0.")
        return 0
    logger.info("Рассчитываем сумму, отложенную в «Инвесткопилку» за указанный месяц.")
    valid_operations = filter_valid_operations(operations)
    year_str, month_str = month.split("-")
    date_str = get_last_day_of_month(int(year_str), int(month_str))
    filtered = filter_by_date(valid_operations, date_str, period="M")
    df = pd.DataFrame.from_records(filtered)
    op = df[df["Сумма операции"] < 0]["Сумма операции"].abs()
    investitions = round(sum(map(lambda x: 0 if x == 0 else limit - x, op % limit)), 2)
    logger.info(f"Результат: {investitions}.")
    return investitions
