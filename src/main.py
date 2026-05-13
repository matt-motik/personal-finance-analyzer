import sys
from datetime import datetime
import questionary

from utils import get_operations_excel, validate_datetime
from views import get_main_page_json, get_events_json


def enter_datetime() -> str:
    while True:
        date_str = questionary.text(
            "Введите дату (ГГГГ-ММ-ДД ЧЧ:ММ:СС):", default=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ).ask()

        if validate_datetime(date_str):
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
                print(f"Вызвать функцию  проверки Выгодные категории повышенного кешбэка")
                print(f"=" * 60)
            case "Инвесткопилка":
                print(f"=" * 60)
                print(f"Вызвать функцию  проверки Инвесткопилка")
                print(f"=" * 60)
            case "Простой поиск":
                print(f"=" * 60)
                print(f"Вызвать функцию  проверки Простой поиск")
                print(f"=" * 60)
            case "Поиск по телефонным номерам":
                print(f"=" * 60)
                print(f"Вызвать функцию  проверки Поиск по телефонным номерам")
                print(f"=" * 60)
            case "Поиск переводов физическим лицам":
                print(f"=" * 60)
                print(f"Вызвать функцию  проверки Поиск переводов физическим лицам")
                print(f"=" * 60)
            case "🔙 Назад":
                return


def reports_menu():
    """Подменю профиля"""
    menu_list = ["Траты по категории", "Траты по дням недели", "Траты в рабочий/выходной день", "🔙 Назад"]
    while True:
        choice = questionary.select("Отчеты", choices=menu_list).ask()

        match choice:
            case "Траты по категории":
                print(f"Вызвать функцию  проверки Траты по категории")
            case "Траты по дням недели":
                print(f"=" * 60)
                print(f"Вызвать функцию  проверки Траты по дням недели")
                print(f"=" * 60)
            case "Траты в рабочий/выходной день":
                print(f"=" * 60)
                print(f"Вызвать функцию  проверки Траты в рабочий/выходной день")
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
