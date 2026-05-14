import json
import sys
from datetime import datetime

import pandas as pd
import questionary

from reports import spending_by_category, spending_by_weekday, spending_by_workday
from services import get_best_cashback_categories, investment_bank, simple_search, search_by_phone, search_by_person
from utils import get_operations_excel, validate_datetime, validate_int
from views import get_main_page_json, get_events_json


def enter_datetime(message:str = "Введите дату (ГГГГ-ММ-ДД ЧЧ:ММ:СС):", date_format: str = "%Y-%m-%d %H:%M:%S") -> str:
    while True:
        date_str = questionary.text(
            message, default=datetime.now().strftime(date_format)
        ).ask()

        if validate_datetime(date_str, date_format):
            return date_str
        else:
            print("❌ Неверный формат. Попробуйте ещё раз.\n")


def print_main_page_response() -> None:
    op = get_operations_excel("operations.xlsx")
    date_str = enter_datetime()
    result = get_main_page_json(op, date_str)
    print(result)


def print_events_response() -> None:
    op = get_operations_excel("operations.xlsx")
    date_str = enter_datetime()
    period = questionary.select(
        """Выберете период:
W — неделя, на которую приходится дата;
M — месяц, на который приходится дата;
Y — год, на который приходится дата;
ALL — все данные до указанной даты.""",
        ["W", "M", "Y", "ALL"]).ask()
    result = get_events_json(op, date_str, period)
    print(result)


def web_menu():
    """Подменю настроек"""
    menu_list = ["Главная", "События", "🔙 Назад"]
    while True:
        choice = questionary.select("Веб-страницы:", choices=menu_list).ask()

        match choice:
            case "Главная":
                print(f"=" * 60)
                print_main_page_response()
                print(f"=" * 60)
            case "События":
                print(f"=" * 60)
                print_events_response()
                print(f"=" * 60)
            case "🔙 Назад":
                return


def print_best_cashback_categories_response() -> None:
    op = get_operations_excel("operations.xlsx")
    year = questionary.text(
        f"Введите год (2000 - {datetime.now().strftime('%Y')}):",
        default=datetime.now().strftime("%Y"),
        validate=lambda x: validate_int(x, 2000,
                                        datetime.now().year) or f"❌ Введите целое число от 2000 до {datetime.now().strftime('%Y')}",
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
    op = get_operations_excel("operations.xlsx")
    date_str = enter_datetime("Введите год-месяц:",date_format = "%Y-%m")
    limit = questionary.select(
        "Выберете сумму округления:",
        ["10", "50", "100"]).ask()
    if limit is None:
        print("Ввод отменён.")
        return
    result = investment_bank( date_str,op, int(limit))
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
    op = get_operations_excel("operations.xlsx")
    result = search_by_phone(op)
    print(json.dumps(result, ensure_ascii=False, indent=4))

def print_search_by_person_response() -> None:
    op = get_operations_excel("operations.xlsx")
    result = search_by_person(op)
    print(json.dumps(result, ensure_ascii=False, indent=4))


def services_menu():
    """Подменю профиля"""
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

        match choice:
            case "Выгодные категории повышенного кешбэка":
                print(f"=" * 60)
                print_best_cashback_categories_response()
                print(f"=" * 60)
            case "Инвесткопилка":
                print(f"=" * 60)
                print_investment_bank_response()
                print(f"=" * 60)
            case "Простой поиск":
                print(f"=" * 60)
                print_simple_search_response()
                print(f"=" * 60)
            case "Поиск по телефонным номерам":
                print(f"=" * 60)
                print_search_by_phone_response()
                print(f"=" * 60)
            case "Поиск переводов физическим лицам":
                print(f"=" * 60)
                print_search_by_person_response()
                print(f"=" * 60)
            case "🔙 Назад":
                return

def print_spending_by_category() -> None:
    op = get_operations_excel("operations.xlsx")
    df = pd.DataFrame(op)
    date_str = enter_datetime("Введите год-месяц:")
    category = questionary.text("Введите категорию для поиска:").ask()
    if category is None or category.strip() == "":
        print("Поиск отменён или пустая строка.")
        return
    result = spending_by_category( df, category, date_str )
    print(result.to_json(orient="records", force_ascii=False, indent=4))


def print_spending_by_weekday() -> None:
    op = get_operations_excel("operations.xlsx")
    df = pd.DataFrame(op)
    date_str = enter_datetime("Введите год-месяц:")
    result = spending_by_weekday( df, date_str )
    print(result.to_json(orient="records", force_ascii=False, indent=4))


def print_spending_by_workday() -> None:
    op = get_operations_excel("operations.xlsx")
    df = pd.DataFrame(op)
    date_str = enter_datetime("Введите год-месяц:")
    result = spending_by_workday( df, date_str )
    print(result.to_json(orient="records", force_ascii=False, indent=4))


def reports_menu():
    """Подменю профиля"""
    menu_list = ["Траты по категории", "Траты по дням недели", "Траты в рабочий/выходной день", "🔙 Назад"]
    while True:
        choice = questionary.select("Отчеты", choices=menu_list).ask()

        match choice:
            case "Траты по категории":
                print(f"=" * 60)
                print_spending_by_category()
                print(f"=" * 60)
            case "Траты по дням недели":
                print(f"=" * 60)
                print_spending_by_weekday()
                print(f"=" * 60)
            case "Траты в рабочий/выходной день":
                print(f"=" * 60)
                print_spending_by_workday()
                print(f"=" * 60)
            case "🔙 Назад":
                return


def main_menu():
    """Главное меню"""
    menu_list = ["Веб-страницы", "Сервисы", "Отчеты", "Выход"]
    while True:
        choice = questionary.select("Задачи по категориям:", choices=menu_list).ask()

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
