"""Модуль реализующий вспомогательные функции."""
import os

import pandas as pd

from config import get_data_dir
from logger import create_logger

logger = create_logger(__name__)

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