"""Модуль реализующий вспомогательные функции."""
from datetime import datetime
import os

import pandas as pd

from logger_creator import create_logger
from path import get_data_dir

logger = create_logger(__name__)

def validate_datetime(text: str | None) -> bool:
    """Проверяет, соответствует ли строка формату даты 'YYYY-MM-DD HH:MM:SS'.

    Args:
        text: Строка для проверки или None.

    Returns:
        True, если строка соответствует формату, иначе False.

    Example:
        >>> validate_datetime("2025-05-13 12:30:00")
        True
        >>> validate_datetime("не дата")
        False
        >>> validate_datetime(None)
        False
    """
    try:
        datetime.strptime(text.strip(), "%Y-%m-%d %H:%M:%S")
        return True
    except ValueError:
        return False


def get_operations_excel(filepath: str) -> list[dict]:
    """Функция для считывания финансовых операций из Excel.

    Args:
        filepath: Имя  Excel-файла с операциями. Файл ищется в папке с данными.

    Returns:
        Список операций.
        Если Excel-файл пустой или не найден, возвращается пустой список.

    Example:

        >>> my_operations = get_operations_excel("operations.xlsx")
    """
    logger.info(f"Проверка Excel-файла '{filepath}' на существование")
    if filepath:
        filepath = os.path.join(get_data_dir(), filepath)
        if os.path.exists(filepath):
            logger.info(f"Excel-файл '{filepath}' существует")
            logger.info(f"Открываем Excel-файл '{filepath}' на чтение")
            try:
                operations_df = pd.read_excel(filepath)
                operations_df = operations_df.dropna(how="all").reset_index(drop=True)
                operations_df = operations_df.convert_dtypes()
                operations = operations_df.to_dict(orient="records")
                logger.info("Операции успешно прочитаны")
                return operations
            except Exception as err:
                logger.error(f"Не удалось прочитать данные из Excel-файла. Возвращаем []. {str(err)}", exc_info=True)
                return []
    logger.error("Неверный путь. Возвращаем []")
    return []


def filter_by_date(operations: list[dict], date_str: str, period: str = "M") -> list[dict]:
    """Фильтрует операции по заданному периоду относительно переданной даты.

    Args:
        operations: Список словарей с данными об операциях.
        date_str: Строка с датой и временем в формате 'YYYY-MM-DD HH:MM:SS'.
        period: Период фильтрации:
            'W' — с начала недели, на которую выпадает дата,
            'M' — с начала месяца (по умолчанию),
            'Y' — с начала года,
            'ALL' — все операции до переданной даты.

    Returns:
        Отфильтрованный список операций в заданном диапазоне.
    """
    logger.info("Определяем дату начала периода")
    start_date = None
    end_date = pd.to_datetime(date_str)
    if period == "W":
        start_date = end_date - pd.Timedelta(days=end_date.weekday())
    elif period == "M":
        start_date = end_date.replace(day=1)
    elif period == "Y":
        start_date = end_date.replace(day=1, month=1)
    elif period == "ALL":
        start_date = None

    df = pd.DataFrame(operations)
    logger.info("Преобразуем строковые даты в таймстемп.")
    if not pd.api.types.is_datetime64_any_dtype(df["Дата операции"]):
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")
    logger.info("Фильтруем начало периода.")
    if start_date:
        df = df[df["Дата операции"] >= pd.to_datetime(start_date)]
    logger.info("Фильтруем конец периода.")
    if end_date:
        df = df[df["Дата операции"] <= pd.to_datetime(end_date)]
    logger.info("Преобразуем таймстемп в строковые даты.")
    df["Дата операции"] = df["Дата операции"].dt.strftime("%d.%m.%Y %H:%M:%S")
    df["Дата платежа"] = df["Дата платежа"].dt.strftime("%d.%m.%Y")
    logger.info("Возвращаем отфильтрованные операции.")
    return df.to_dict(orient="records")


def filter_valid_operations(operations: list[dict]) -> list[dict]:
    """Фильтрует операции, оставляя только успешные (статус 'OK').

    Args:
        operations: Список словарей с данными об операциях.

    Returns:
        Отфильтрованный список операций, где статус равен 'OK'.

    Example:
        >>> ops = [{"Статус": "OK", "Сумма": 100}, {"Статус": "FAILED", "Сумма": 200}]
        >>> filter_valid_operations(ops)
        [{"Статус": "OK", "Сумма": 100}]
    """
    logger.info("Фильтруем операции, оставляя только успешные (статус 'OK').")
    df = pd.DataFrame(operations)
    df = df[df["Статус"] == "OK"]
    logger.info("Возвращаем отфильтрованные операции.")
    return df.to_dict(orient="records")


def convert_date_format(date_str: str) -> str:
    """Преобразует дату из формата 'YYYY-MM-DD HH:MM:SS' в 'dd.mm.yyyy'.

    Args:
        date_str: Строка с датой и временем в формате 'YYYY-MM-DD HH:MM:SS'.

    Returns:
        Строка с датой в формате 'dd.mm.yyyy'.
    """
    ...
