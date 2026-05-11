"""Модуль реализующий вспомогательные функции."""

import logging
import os

import pandas as pd

os.makedirs("logs", exist_ok=True)

logger = logging.getLogger(__name__)
file_handler = logging.FileHandler(f"logs/{__name__}.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)

def get_transactions_excel(filepath: str) -> list[dict]:
    """Функция для считывания финансовых операций из Excel.

    Args:
        filepath: Путь к Excel-файлу транзакций.

    Returns:
        Список транзакций.
        Если Excel-файл пустой или не найден, возвращается пустой список.

    Example:

        >>> transactions = get_transactions_excel("data/transactions_excel.xlsx")
    """
    logger.debug(f"Проверка Excel-файла '{filepath}' на существование")
    if filepath:
        if os.path.exists(filepath):
            logger.debug(f"Excel-файл '{filepath}' существует")
            logger.debug(f"Открываем Excel-файл '{filepath}' на чтение")
            try:
                transactions_df = pd.read_excel(filepath)
                transactions_df = transactions_df.dropna(how="all").reset_index(drop=True)
                transactions_df = transactions_df.convert_dtypes()
                transactions = transactions_df.to_dict(orient="records")
                logger.debug("Транзакции успешно прочитаны")
                return transactions
            except Exception as err:
                logger.error(f"Не удалось прочитать данные из Excel-файла. Возвращаем []. {str(err)}", exc_info=True)
                return []
    logger.error("Неверный путь. Возвращаем []")
    return []