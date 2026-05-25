"""Модуль имитирующий работу фронтенда."""

from datetime import datetime
import json
import sys
from typing import cast

import pandas as pd
import questionary

from reports import spending_by_category
from reports import spending_by_weekday
from reports import spending_by_workday
from services import get_best_cashback_categories
from services import investment_bank
from services import search_by_person
from services import search_by_phone
from services import simple_search
from utils import get_operations_excel
from utils import validate_datetime
from utils import validate_int
from views import get_events_json
from views import get_main_page_json


def enter_datetime(
        message: str = "Введите дату (ГГГГ-ММ-ДД ЧЧ:ММ:СС):", date_format: str = "%Y-%m-%d %H:%M:%S"
) -> str:
    """Ввод даты и времени."""
    while True:
        date_str = questionary.text(message, default=datetime.now().strftime(date_format)).ask()

        if validate_datetime(date_str, date_format):
            return cast(str, date_str)
        else:
            print("❌ Неверный формат. Попробуйте ещё раз.\n")


def print_main_page_response() -> None:
    """Показать JSON-ответ для главной страницы."""
    op = get_operations_excel("operations.xlsx")
    date_str = enter_datetime()
    result = get_main_page_json(op, date_str)
    print(result)


def print_events_response() -> None:
    """Показать JSON-ответ для страницы событий."""
    op = get_operations_excel("operations.xlsx")
    date_str = enter_datetime()
    period = questionary.select(
        """Выберете период:
W — неделя, на которую приходится дата;
M — месяц, на который приходится дата;
Y — год, на который приходится дата;
ALL — все данные до указанной даты.""",
        ["W", "M", "Y", "ALL"],
    ).ask()
    result = get_events_json(op, date_str, period)
    print(result)


def web_menu() -> None:
    """Подменю веб страниц."""
    menu_list = ["Главная", "События", "🔙 Назад"]
    while True:
        choice = questionary.select("Веб-страницы:", choices=menu_list).ask()
        if choice is None:
            return
        match choice:
            case "Главная":
                print("=" * 60)
                print_main_page_response()
                print("=" * 60)
            case "События":
                print("=" * 60)
                print_events_response()
                print("=" * 60)
            case "🔙 Назад":
                return


def print_best_cashback_categories_response() -> None:
    """Показать выгодные категории для повышенного кешбэка за указанный месяц."""
    op = get_operations_excel("operations.xlsx")
    year = questionary.text(
        f"Введите год (2000 - {datetime.now().strftime('%Y')}):",
        default=datetime.now().strftime("%Y"),
        validate=lambda x: validate_int(x, 2000, datetime.now().year)
                           or f"❌ Введите целое число от 2000 до {datetime.now().strftime('%Y')}",
    ).ask()
    month = questionary.text(
        "Введите номер месяца (1-12):",
        default=datetime.now().strftime("%m"),
        validate=lambda x: validate_int(x, 1, 12) or "❌ Введите целое число от 1 до 12",
    ).ask()
    if year is None or month is None:
        print("Ввод отменён.")
        return
    result = get_best_cashback_categories(op, int(year), int(month))
    print(json.dumps(result, ensure_ascii=False, indent=4))


def print_investment_bank_response() -> None:
    """Показать сумму, отложенную в «Инвесткопилку» за указанный месяц."""
    op = get_operations_excel("operations.xlsx")
    date_str = enter_datetime("Введите год-месяц:", date_format="%Y-%m")
    limit = questionary.select("Выберете сумму округления:", ["10", "50", "100"]).ask()
    if limit is None:
        print("Ввод отменён.")
        return
    result = investment_bank(date_str, op, int(limit))
    print(result)


def print_simple_search_response() -> None:
    """Запрашивает строку поиска и выводит результат простого поиска."""
    op = get_operations_excel("operations.xlsx")
    query = questionary.text("Введите строку для поиска:").ask()
    if query is None or query.strip() == "":
        print("Поиск отменён или пустая строка.")
        return
    result = simple_search(op, query)
    print(json.dumps(result, ensure_ascii=False, indent=4))


def print_search_by_phone_response() -> None:
    """Поиск транзакции, содержащие мобильные номера в описании."""
    op = get_operations_excel("operations.xlsx")
    result = search_by_phone(op)
    print(json.dumps(result, ensure_ascii=False, indent=4))


def print_search_by_person_response() -> None:
    """Поиск транзакции переводов физическим лицам."""
    op = get_operations_excel("operations.xlsx")
    result = search_by_person(op)
    print(json.dumps(result, ensure_ascii=False, indent=4))


def services_menu() -> None:
    """Подменю сервисов."""
    menu_list = [
        "Выгодные категории повышенного кешбэка",
        "Инвесткопилка",
        "Простой поиск",
        "Поиск по телефонным номерам",
        "Поиск переводов физическим лицам",
        "🔙 Назад",
    ]
    while True:
        choice = questionary.select("Сервисы", choices=menu_list).ask()
        if choice is None:
            return
        match choice:
            case "Выгодные категории повышенного кешбэка":
                print("=" * 60)
                print_best_cashback_categories_response()
                print("=" * 60)
            case "Инвесткопилка":
                print("=" * 60)
                print_investment_bank_response()
                print("=" * 60)
            case "Простой поиск":
                print("=" * 60)
                print_simple_search_response()
                print("=" * 60)
            case "Поиск по телефонным номерам":
                print("=" * 60)
                print_search_by_phone_response()
                print("=" * 60)
            case "Поиск переводов физическим лицам":
                print("=" * 60)
                print_search_by_person_response()
                print("=" * 60)
            case "🔙 Назад":
                return


def print_spending_by_category() -> None:
    """Траты по категориям."""
    op = get_operations_excel("operations.xlsx")
    df = pd.DataFrame(op)
    date_str = enter_datetime("Введите год-месяц:")
    category = questionary.text("Введите категорию для поиска:").ask()
    if category is None or category.strip() == "":
        print("Поиск отменён или пустая строка.")
        return
    result = spending_by_category(df, category, date_str)
    print(result.to_json(orient="records", force_ascii=False, indent=4))


def print_spending_by_weekday() -> None:
    """Траты по дням недели."""
    op = get_operations_excel("operations.xlsx")
    df = pd.DataFrame(op)
    date_str = enter_datetime("Введите год-месяц:")
    result = spending_by_weekday(df, date_str)
    print(result.to_json(orient="records", force_ascii=False, indent=4))


def print_spending_by_workday() -> None:
    """Траты в выходные и рабочие дни."""
    op = get_operations_excel("operations.xlsx")
    df = pd.DataFrame(op)
    date_str = enter_datetime("Введите год-месяц:")
    result = spending_by_workday(df, date_str)
    print(result.to_json(orient="records", force_ascii=False, indent=4))


def reports_menu() -> None:
    """Подменю отчётов."""
    menu_list = ["Траты по категории", "Траты по дням недели", "Траты в рабочий/выходной день", "🔙 Назад"]
    while True:
        choice = questionary.select("Отчеты", choices=menu_list).ask()
        if choice is None:
            return
        match choice:
            case "Траты по категории":
                print("=" * 60)
                print_spending_by_category()
                print("=" * 60)
            case "Траты по дням недели":
                print("=" * 60)
                print_spending_by_weekday()
                print("=" * 60)
            case "Траты в рабочий/выходной день":
                print("=" * 60)
                print_spending_by_workday()
                print("=" * 60)
            case "🔙 Назад":
                return


def main_menu() -> None:
    menu_list = ["Веб-страницы", "Сервисы", "Отчеты", "Выход"]
    while True:
        choice = questionary.select("Задачи по категориям:", choices=menu_list).ask()
        if choice is None:
            print("\n👋 До свидания!")
            sys.exit(0)

        match choice:
            case "Веб-страницы":
                web_menu()
            case "Сервисы":
                services_menu()
            case "Отчеты":
                reports_menu()
            case "Выход":
                print("👋 До свидания!")
                break



if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n👋 Прервано пользователем.")
        sys.exit(0)
