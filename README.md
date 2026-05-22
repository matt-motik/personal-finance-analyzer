# Personal finance analyzer
Учебный проект. Представляет собой частичную реализацию некоторых банковских сервисов.
Это консольное приложение для анализа и фильтрации банковских операций. Программа поддерживает загрузку данных из Excel файлов, предоставляя пользователю гибкие инструменты для работы с финансовыми операциями.
### 🚀 Возможности программы

- **Источник данных** — загрузка транзакций из Excel файлов


## Содержание
- [Технологии](#технологии)
- [Установка](#установка)
- [Разработка](#разработка)
- [Тестирование](#тестирование)
- [Deploy и CI/CD](#deploy-и-cicd)
- [Contributing](#contributing)
- [FAQ](#faq)
- [To do](#to-do)
- [Команда проекта](#команда-проекта)


<div id="технологии"></div>

## Технологии
- [Python](https://www.python.org/)
- [pandas](https://pandas.pydata.org/) — обработка Excel файлов
- [requests](https://docs.python-requests.org/) — HTTP-запросы к API конвертации валют
- [pytest](https://docs.pytest.org/) — тестирование с покрытием
- [poetry](https://python-poetry.org/) — управление зависимостями
- [yfinance](https://pypi.org/project/yfinance/) — получение цен акций
- [questionary](https://pypi.org/project/questionary/) — интерактивное меню

<div id="установка"></div>

## Установка
Для управления зависимостями в проекте используется [Poetry](https://python-poetry.org).

1. Клонируйте репозиторий:
```
git clone https://github.com/matt-motik/personal-finance-analyzer.git
cd personal-finance-analyzer
poetry install
```

<div id="разработка"></div>

## Разработка
<!-- СЕКЦИЯ_AUTO_API: СТАРТ -->
### 📚 Документация API

*Этот раздел генерируется автоматически из docstring.*

| Модуль | Функция/Класс | Краткое описание |
|--------|---------------|------------------|
| [**`config.py`**](docs/api/config.md) | | |
| | [🔧 get_user_currencies](docs/api/config.md#get_user_currencies) | Функция для получения списка валют из настроек. |
| | [🔧 get_user_stocks](docs/api/config.md#get_user_stocks) | Функция для получения списка тикеров акций из настроек. |
| [**`decorators.py`**](docs/api/decorators.md) | | |
| | [🔧 report](docs/api/decorators.md#report) | Декоратор для сохранения результата функции-отчёта в JSON-файл. |
| | [🔧 decorator](docs/api/decorators.md#decorator) | Декоратор для обёртки функции. |
| | [🔧 wrapper](docs/api/decorators.md#wrapper) | Обёртка, выполняющая логирование. |
| [**`external_api.py`**](docs/api/external_api.md) | | |
| | [🔧 get_currency_rates](docs/api/external_api.md#get_currency_rates) | Функция получения курса валют. |
| | [🔧 get_stock_rate](docs/api/external_api.md#get_stock_rate) | Функция получения курса акций. |
| [**`logger_creator.py`**](docs/api/logger_creator.md) | | |
| | [🔧 create_logger](docs/api/logger_creator.md#create_logger) | Функция для создания логгера. |
| [**`main.py`**](docs/api/main.md) | | |
| | [🔧 enter_datetime](docs/api/main.md#enter_datetime) | Ввод даты и времени. |
| | [🔧 print_main_page_response](docs/api/main.md#print_main_page_response) | Показать JSON-ответ для главной страницы. |
| | [🔧 print_events_response](docs/api/main.md#print_events_response) | Показать JSON-ответ для страницы событий. |
| | [🔧 web_menu](docs/api/main.md#web_menu) | Подменю веб страниц. |
| | [🔧 print_best_cashback_categories_response](docs/api/main.md#print_best_cashback_categories_response) | Показать выгодные категории для повышенного кешбэка за указанный месяц. |
| | [🔧 print_investment_bank_response](docs/api/main.md#print_investment_bank_response) | Показать сумму, отложенную в «Инвесткопилку» за указанный месяц. |
| | [🔧 print_simple_search_response](docs/api/main.md#print_simple_search_response) | Запрашивает строку поиска и выводит результат простого поиска. |
| | [🔧 print_search_by_phone_response](docs/api/main.md#print_search_by_phone_response) | Поиск транзакции, содержащие мобильные номера в описании. |
| | [🔧 print_search_by_person_response](docs/api/main.md#print_search_by_person_response) | Поиск транзакции переводов физическим лицам. |
| | [🔧 services_menu](docs/api/main.md#services_menu) | Подменю сервисов. |
| | [🔧 print_spending_by_category](docs/api/main.md#print_spending_by_category) | Траты по категориям. |
| | [🔧 print_spending_by_weekday](docs/api/main.md#print_spending_by_weekday) | Траты по дням недели. |
| | [🔧 print_spending_by_workday](docs/api/main.md#print_spending_by_workday) | Траты в выходные и рабочие дни. |
| | [🔧 reports_menu](docs/api/main.md#reports_menu) | Подменю отчётов. |
| [**`path.py`**](docs/api/path.md) | | |
| | [🔧 get_log_path](docs/api/path.md#get_log_path) | Функция для получения пути к папке с логами. |
| | [🔧 get_root_dir](docs/api/path.md#get_root_dir) | Функция для получения пути к корневой папке проекта. |
| | [🔧 get_data_dir](docs/api/path.md#get_data_dir) | Функция для получения пути к папке с данными. |
| [**`reports.py`**](docs/api/reports.md) | | |
| | [🔧 spending_by_category](docs/api/reports.md#spending_by_category) | Возвращает траты по заданной категории за последние три месяца. |
| | [🔧 spending_by_weekday](docs/api/reports.md#spending_by_weekday) | Возвращает средние траты по дням недели за последние три месяца. |
| | [🔧 spending_by_workday](docs/api/reports.md#spending_by_workday) | Возвращает средние траты в рабочие и выходные дни за последние три месяца. |
| [**`services.py`**](docs/api/services.md) | | |
| | [🔧 simple_search](docs/api/services.md#simple_search) | Ищет транзакции по подстроке в описании или категории. |
| | [🔧 search_by_phone](docs/api/services.md#search_by_phone) | Ищет транзакции, содержащие мобильные номера в описании. |
| | [🔧 search_by_person](docs/api/services.md#search_by_person) | Ищет транзакции переводов физическим лицам. |
| | [🔧 get_best_cashback_categories](docs/api/services.md#get_best_cashback_categories) | Анализирует выгодные категории для повышенного кешбэка за указанный месяц. |
| | [🔧 investment_bank](docs/api/services.md#investment_bank) | Рассчитывает сумму, отложенную в «Инвесткопилку» за указанный месяц. |
| [**`utils.py`**](docs/api/utils.md) | | |
| | [🔧 validate_datetime](docs/api/utils.md#validate_datetime) | Проверяет, соответствует ли строка формату даты 'YYYY-MM-DD HH:MM:SS'. |
| | [🔧 validate_int](docs/api/utils.md#validate_int) | Проверяет, является ли строка целым числом в заданном диапазоне. |
| | [🔧 get_operations_excel](docs/api/utils.md#get_operations_excel) | Функция для считывания финансовых операций из Excel. |
| | [🔧 get_last_day_of_month](docs/api/utils.md#get_last_day_of_month) | Возвращает последний день указанного месяца в формате 'YYYY-MM-DD'. |
| | [🔧 filter_by_date](docs/api/utils.md#filter_by_date) | Фильтрует операции по заданному периоду относительно переданной даты. |
| | [🔧 convert_timestamps_to_str](docs/api/utils.md#convert_timestamps_to_str) | Конвертирует колонки с датами из Timestamp в строки нужного формата. |
| | [🔧 filter_valid_operations](docs/api/utils.md#filter_valid_operations) | Фильтрует операции, оставляя только успешные (статус 'OK'). |
| [**`views.py`**](docs/api/views.md) | | |
| | [🔧 get_greeting](docs/api/views.md#get_greeting) | Возвращает приветствие в зависимости от времени суток. |
| | [🔧 get_cards_info](docs/api/views.md#get_cards_info) | Группирует операции по картам и рассчитывает расходы и кешбэк. |
| | [🔧 get_top_transactions](docs/api/views.md#get_top_transactions) | Возвращает топ-N транзакций по сумме платежа. |
| | [🔧 get_currency_rates_for_view](docs/api/views.md#get_currency_rates_for_view) | Получает текущие курсы валют из настроек пользователя через external_api. |
| | [🔧 get_stock_prices_for_view](docs/api/views.md#get_stock_prices_for_view) | Получает текущие цены акций S&P 500 из настроек пользователя через external_api. |
| | [🔧 get_expenses_info](docs/api/views.md#get_expenses_info) | Анализирует расходные операции и группирует по категориям. |
| | [🔧 get_income_info](docs/api/views.md#get_income_info) | Анализирует операции поступлений и группирует по категориям. |
| | [🔧 get_main_page_json](docs/api/views.md#get_main_page_json) | Формирует JSON-ответ для главной страницы. |
| | [🔧 get_events_json](docs/api/views.md#get_events_json) | Формирует JSON-ответ для страницы событий. |

> 📘 **Полная документация** с примерами и описанием параметров доступна в папке [`docs/api`](docs/api).

<!-- СЕКЦИЯ_AUTO_API: КОНЕЦ -->
### Требования
В разработке
### Установка зависимостей
```poetry install```
### Запуск программы
```poetry run python src/main.py```
### Создание билда
В разработке

<div id="тестирование"></div>

## 🧪 Тестирование
main.py не тестируется
<!-- СЕКЦИЯ_AUTO_TEST: СТАРТ -->

*Этот раздел генерируется автоматически на основании данных `poetry run pytest`.*

### 📊 Результаты тестов SRC

```
📈 Покрытие кода:
tests/test_config.py ......                                              [  6%]
tests/test_decorators.py ...                                             [  9%]
tests/test_external_api.py .....                                         [ 14%]
tests/test_logger_creator.py ..                                          [ 16%]
tests/test_path.py ...                                                   [ 19%]
tests/test_reports.py ..............                                     [ 34%]
tests/test_services.py ........................                          [ 59%]
tests/test_utils.py ................                                     [ 76%]
tests/test_views.py .......................                              [100%]
src/__init__.py             0      0   100%
src/config.py              40      0   100%
src/decorators.py          37      0   100%
src/external_api.py        68      0   100%
src/logger_creator.py      15      0   100%
src/main.py               176    176     0%   3-252
src/path.py                10      0   100%
src/reports.py             89      0   100%
src/services.py            95      0   100%
src/utils.py               97      0   100%
src/views.py              127      0   100%
TOTAL                     754    176    77%
Coverage HTML written to dir htmlcov/src

🎯 Результаты тестов src:
tests/test_decorators.py ...                                             [  9%]
tests/test_external_api.py .....                                         [ 14%]
tests/test_logger_creator.py ..                                          [ 16%]
tests/test_path.py ...                                                   [ 19%]
tests/test_reports.py ..............                                     [ 34%]
tests/test_services.py ........................                          [ 59%]
tests/test_utils.py ................                                     [ 76%]
tests/test_views.py .......................                              [100%]
================================ tests coverage ================================
-----------------------------------------------------
-----------------------------------------------------
============================== 96 passed in 0.49s ==============================
```

> 📊 **HTML отчёт покрытия**: [`htmlcov/index.html`](htmlcov/src/index.html)



<!-- СЕКЦИЯ_AUTO_TEST: КОНЕЦ -->
## Deploy и CI/CD
В разработке


## Contributing
В разработке — [Contributing.md](./CONTRIBUTING.md).

## FAQ
В разработке

## To do
- [x] Структура проекта, `pyproject.toml`, `README.md`, `.gitignore`
- [x] Виртуальное окружение, установка зависимостей через Poetry
- [x] `readme_gen.py` — скрипт генерации README
- [x] `lint.ps1` — скрипт литеров, форматеров, типизаторов и др
- [x] `main.py` — меню на questionary с заглушками
- [x] `utils.py` — чтение Excel-файла, функция диапазона дат
- [x] `external_api.py` — Frankfurter API (курсы валют)
- [x] `external_api.py` — yfinance (цены акций S&P 500)
- [x] `views.py` — Главная (приветствие, карты, топ-5, курсы, акции)
- [x] `views.py` — События (расходы/поступления по категориям, переводы/наличные)
- [x] `services.py` — Простой поиск
- [x] `services.py` — Поиск по телефонным номерам
- [x] `services.py` — Поиск переводов физическим лицам
- [x] `services.py` — Выгодные категории повышенного кешбэка
- [x] `services.py` — Инвесткопилка
- [x] `reports.py` — Декоратор для отчётов (с параметром и без)
- [x] `reports.py` — Траты по категории
- [x] `reports.py` — Траты по дням недели
- [x] `reports.py` — Траты в рабочий / выходной день
- [x] Тесты ко всем модулям (`utils`, `views`, `services`, `reports`)
- [x] Логирование во всех модулях
- [x] `.env` и `.env.example`
- [x] Финальная вычитка документации и обновление README
- [x] Обновить документацию

## Команда проекта
- Matvey Bakirov — [mabakirov@gmail.com](mailto:mabakirov@gmail.com) — Back-End Engineer
 