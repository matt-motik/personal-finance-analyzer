"""Модуль для декораторов."""
import json
import os
from datetime import datetime
from functools import wraps
from typing import Callable, Optional, Any, cast

import pandas as pd

from path import get_log_path


def report(filename: Optional[str] = None) -> Callable:
    """Декоратор для сохранения результата функции-отчёта в JSON-файл.

    Может использоваться с параметром или без:
        @report
        def my_report(...): ...

        @report(filename="custom.json")
        def my_report(...): ...

    Args:
        filename: Имя файла для сохранения отчёта (опционально).
            Если не указано, формируется автоматически:
            'report_<имя_функции>_<YYYY-MM-DD_HH-MM-SS>.json'.

    Returns:
        Декорированная функция.
    """
    def decorator(func: Callable) -> Callable:
        """Декоратор для обёртки функции."""

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            """Обёртка, выполняющая логирование."""
            result = None
            directory = get_log_path()
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
            filepath = ""
            if filename:
                filepath = os.path.join(directory, filename)
            else:
                fname = f"report_{func.__name__}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"
                filepath = os.path.join(directory, fname)

            # if not os.path.exists(filepath):
            #     with open(filepath, "w", encoding="utf-8") as f:
            #         f.write("")

            def __print_or_write(file_str: str | None, message_str: str) -> None:
                if file_str:
                    with open(file_str, "a", encoding="utf-8") as f:
                        f.write(message_str + "\n")
                else:
                    print(message_str)

            try:

                result = cast(pd.DataFrame,func(*args, **kwargs))
                message = result.to_json(orient="records", force_ascii=False, indent=4)
                __print_or_write(filepath, message)
            except Exception as err:
                message = f"{func.__name__} error: {err} Inputs: {args}, {kwargs}"
                __print_or_write(filepath, message)
                raise

            return result

        return wrapper

    return decorator


