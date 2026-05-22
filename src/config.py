"""Модуль реализующий работу с настройками."""

import json
import os
from typing import Any
from typing import cast

from logger_creator import create_logger
from path import get_root_dir

logger = create_logger(__name__)


def _load_user_settings() -> dict[str, Any]:
    """Функция для загрузки пользовательских настроек."""
    filename = "user_settings.json"
    filepath = os.path.join(get_root_dir(), filename)
    logger.info(f"Проверка JSON-файла настроек '{filepath}' на существование")

    if os.path.exists(filepath):
        logger.info(f"JSON-файла настроек '{filepath}' существует")
        logger.info(f"Открываем JSON-файл настроек '{filepath}' на чтение")
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                try:
                    logger.debug("Читаем JSON-файл настроек")
                    settings = json.load(f)
                except json.JSONDecodeError as err:
                    logger.error(f"Неверный формат JSON данных. Возвращаем {{}}. {str(err)}", exc_info=True)
                    return {}
                if isinstance(settings, dict):
                    logger.info("Настройки успешно прочитаны")
                    return settings
                else:
                    logger.error("Данные не являются словарём. Возвращаем {}.")
                    return {}
        except (OSError, PermissionError) as err:
            logger.error(f"Не удалось прочитать файл настроек: {err}. Возвращаем {{}}.", exc_info=True)
            return {}
    logger.error("Неверный путь к файлу. Возвращаем {}")
    return {}


def get_user_currencies() -> list[str]:
    """Функция для получения списка валют из настроек."""
    settings = _load_user_settings()
    user_currencies = settings.get("user_currencies", [])
    return cast(list[str], user_currencies)


def get_user_stocks() -> list[str]:
    """Функция для получения списка тикеров акций из настроек."""
    settings = _load_user_settings()
    user_stocks = settings.get("user_stocks", [])
    return cast(list[str], user_stocks)
