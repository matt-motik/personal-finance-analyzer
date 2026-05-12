"""Модуль реализующий работу с настройками."""
import json
import os

from logger import create_logger

ROOT_DIR = str(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOGS_DIR = os.path.join(ROOT_DIR , 'logs')
DATA_DIR = os.path.join(ROOT_DIR , 'data')

logger = create_logger(__name__)

def get_log_path() -> str:
    """Функция для получения пути к папке с логами."""
    return LOGS_DIR

def get_root_dir() -> str:
    """Функция для получения пути к корневой папке проекта."""
    return ROOT_DIR

def get_data_dir() -> str:
    """Функция для получения пути к папке с данными."""
    return DATA_DIR

def _load_user_settings() -> dict:
    """Функция для загрузки пользовательских настроек."""
    filename = "user_settings.json"
    filepath = os.path.join(get_root_dir(), filename)
    logger.info(f"Проверка JSON-файла настроек '{filepath}' на существование")

    if os.path.exists(filepath):
        logger.info(f"JSON-файла настроек '{filepath}' существует")
        logger.info(f"Открываем JSON-файл настроек '{filepath}' на чтение")
        with open(filepath, "r", encoding="utf-8") as f:
            try:
                logger.debug("Читаем JSON-файл настроек")
                settings = json.load(f)
            except json.JSONDecodeError as err:
                logger.error(f"Неверный формат JSON данных. Возвращаем {{}}. {str(err)}", exc_info=True)
                return {}
            if isinstance(settings, dict):
                logger.info("Настройки успешно прочитаны'")
                return settings
            else:
                logger.error("Данные не являются словарём. Возвращаем {}.")
                return {}
    logger.error("Неверный путь к файлу. Возвращаем {}")
    return {}

def get_user_currencies() -> list[str]:
    """Функция для получения списка валют из настроек."""
    settings = _load_user_settings()
    user_currencies = settings.get("user_currencies", [])
    return user_currencies


def get_user_stocks() -> list[str]:
    """Функция для получения списка тикеров акций из настроек."""
    settings = _load_user_settings()
    user_stocks = settings.get("user_stocks", [])
    return user_stocks

