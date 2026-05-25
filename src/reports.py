"""Модуль для формирования отчётов о расходах."""

from datetime import datetime
from typing import Optional

import pandas as pd

from decorators import report
from logger_creator import create_logger
from utils import validate_datetime

logger = create_logger(__name__)


@report("report_category.json")
def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """Возвращает траты по заданной категории за последние три месяца.

    Args:
        transactions: DataFrame с транзакциями (колонки: 'Дата операции', 'Сумма операции', 'Категория').
        category: Название категории для анализа.
        date: Опциональная дата в формате 'YYYY-MM-DD HH:MM:SS'.
            Если не указана, используется текущая дата.

    Returns:
        DataFrame с колонками 'date', 'amount', 'category', 'description',
        отфильтрованный по категории и диапазону дат (последние 3 месяца).

    Example:
        >>> df = spending_by_category(transactions, 'Супермаркеты', '2025-05-14 12:00:00')
    """
    logger.info(f"Формируем отчёт по категории '{category}'.")
    if not isinstance(transactions, pd.DataFrame):
        logger.error("transactions должны быть DataFrame. Возвращаем пустой DataFrame.")
        expected_columns = ["date", "amount", "category", "description"]
        return pd.DataFrame(columns=expected_columns)
    if transactions.empty:
        logger.info("Нет операций для обработки. Возвращаем пустой DataFrame.")
        expected_columns = ["date", "amount", "category", "description"]
        return pd.DataFrame(columns=expected_columns)
    if not isinstance(category, str):
        logger.error("Категория должна быть строкой. Возвращаем пустой DataFrame.")
        expected_columns = ["date", "amount", "category", "description"]
        return pd.DataFrame(columns=expected_columns)
    if category.strip() == "":
        logger.warning("Категория должна быть строкой отличной от пробелов. Возвращаем пустой DataFrame.")
        expected_columns = ["date", "amount", "category", "description"]
        return pd.DataFrame(columns=expected_columns)

    end_date = pd.to_datetime(datetime.now())
    if date is not None:
        if validate_datetime(date):
            end_date = pd.to_datetime(date)
        else:
            logger.warning(f"Неверный формат даты: {date}, установлена текущая дата.")

    start_date = end_date - pd.DateOffset(months=3)

    if not pd.api.types.is_datetime64_any_dtype(transactions["Дата операции"]):
        transactions["Дата операции"] = pd.to_datetime(
            transactions["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce"
        )

    filtered_transactions = (
        transactions[
            (transactions["Дата операции"] >= start_date)
            & (transactions["Дата операции"] <= end_date)
            & (transactions["Категория"].str.lower() == category.lower())
            & (transactions["Сумма операции"] < 0)
        ]
        .rename(
            columns={
                "Дата операции": "date",
                "Сумма операции": "amount",
                "Категория": "category",
                "Описание": "description",
            }
        )[["date", "amount", "category", "description"]]
        .sort_values("date", ascending=False)
    )

    filtered_transactions["amount"] = filtered_transactions["amount"].abs()
    filtered_transactions["date"] = filtered_transactions["date"].dt.strftime("%d.%m.%Y %H:%M:%S")
    return filtered_transactions


@report()
def spending_by_weekday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """Возвращает средние траты по дням недели за последние три месяца.

    Args:
        transactions: DataFrame с транзакциями (колонки: 'Дата операции', 'Сумма операции').
        date: Опциональная дата в формате 'YYYY-MM-DD HH:MM:SS'.
            Если не указана, используется текущая дата.

    Returns:
        DataFrame с колонками 'weekday' (название дня недели) и 'average_spending' (средние траты),
        отсортированный по дням недели (Понедельник–Воскресенье).

    Example:
        >>> df = spending_by_weekday(transactions, '2025-05-14 12:00:00')
    """
    logger.info("Формируем отчёт по средним тратам по дням недели за последние три месяца.")
    if not isinstance(transactions, pd.DataFrame):
        logger.error("transactions должны быть DataFrame. Возвращаем пустой DataFrame.")
        expected_columns = ["weekday", "average_spending"]
        return pd.DataFrame(columns=expected_columns)
    if transactions.empty:
        logger.info("Нет операций для обработки. Возвращаем пустой DataFrame.")
        expected_columns = ["weekday", "average_spending"]
        return pd.DataFrame(columns=expected_columns)

    end_date = pd.to_datetime(datetime.now())
    if date is not None:
        if validate_datetime(date):
            end_date = pd.to_datetime(date)
        else:
            logger.warning(f"Неверный формат даты: {date}, установлена текущая дата.")

    start_date = end_date - pd.DateOffset(months=3)

    if not pd.api.types.is_datetime64_any_dtype(transactions["Дата операции"]):
        transactions["Дата операции"] = pd.to_datetime(
            transactions["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce"
        )

    filtered_transactions = transactions[
        (transactions["Дата операции"] >= start_date)
        & (transactions["Дата операции"] <= end_date)
        & (transactions["Сумма операции"] < 0)
    ]
    filtered_transactions["weekday"] = filtered_transactions["Дата операции"].dt.day_name(locale="ru_RU")
    filtered_transactions["weekday_num"] = filtered_transactions["Дата операции"].dt.weekday
    grouped = (
        filtered_transactions.groupby(["weekday", "weekday_num"])["Сумма операции"].mean().abs().round(2).reset_index()
    )

    sorted_transactions = grouped.sort_values(by="weekday_num", ascending=True)

    result = sorted_transactions.rename(columns={"Сумма операции": "average_spending"})[
        ["weekday", "average_spending"]
    ]

    return result


@report()
def spending_by_workday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """Возвращает средние траты в рабочие и выходные дни за последние три месяца.

    Args:
        transactions: DataFrame с транзакциями (колонки: 'Дата операции', 'Сумма операции').
        date: Опциональная дата в формате 'YYYY-MM-DD HH:MM:SS'.
            Если не указана, используется текущая дата.

    Returns:
        DataFrame с колонками 'day_type' ('Рабочий день' / 'Выходной день') и
        'average_spending' (средние траты).

    Example:
        >>> df = spending_by_workday(transactions, '2025-05-14 12:00:00')
    """
    logger.info("Формируем отчёт по средним тратам в рабочие и выходные дни за последние три месяца.")
    if not isinstance(transactions, pd.DataFrame):
        logger.error("transactions должны быть DataFrame. Возвращаем пустой DataFrame.")
        expected_columns = ["day_type", "average_spending"]
        return pd.DataFrame(columns=expected_columns)
    if transactions.empty:
        logger.info("Нет операций для обработки. Возвращаем пустой DataFrame.")
        expected_columns = ["day_type", "average_spending"]
        return pd.DataFrame(columns=expected_columns)

    end_date = pd.to_datetime(datetime.now())
    if date is not None:
        if validate_datetime(date):
            end_date = pd.to_datetime(date)
        else:
            logger.warning(f"Неверный формат даты: {date}, установлена текущая дата.")

    start_date = end_date - pd.DateOffset(months=3)

    if not pd.api.types.is_datetime64_any_dtype(transactions["Дата операции"]):
        transactions["Дата операции"] = pd.to_datetime(
            transactions["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce"
        )

    filtered_transactions = transactions[
        (transactions["Дата операции"] >= start_date)
        & (transactions["Дата операции"] <= end_date)
        & (transactions["Сумма операции"] < 0)
    ]

    filtered_transactions = filtered_transactions.copy()
    filtered_transactions["day_type"] = filtered_transactions["Дата операции"].dt.weekday.map(
        lambda x: "Рабочий день" if x < 5 else "Выходной день"
    )
    grouped = filtered_transactions.groupby("day_type")["Сумма операции"].mean().abs().round(2)
    result = grouped.reset_index().rename(columns={"Сумма операции": "average_spending"})[
        ["day_type", "average_spending"]
    ]

    return result
