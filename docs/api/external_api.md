# Модуль: `external_api.py`

*Сгенерировано: 2026-05-22 19:52:22*

---

<div id="get_currency_rates"></div>

## get_currency_rates

**Тип:** function

**Кратко:** Функция получения курса валют.

### Полная документация

```python
Функция получения курса валют.

Args:
    from_currency: из какой валюты
    to_currency: в какую валюту (по умолчанию 'RUB')

Returns:
    список словарей с курсом

Example:

    >>> print(get_currency_rates( ["USD","EUR"], "RUB"))
    ... [
            {
                "currency": "EUR",
                "rate": 87.26
            },
            {
                "currency": "USD",
                "rate": 74.18
            }
        ]
```

---

<div id="get_stock_rate"></div>

## get_stock_rate

**Тип:** function

**Кратко:** Функция получения курса акций.

### Полная документация

```python
Функция получения курса акций.

Args:
    stock: имя тикета

Returns:
    курс

Example:

    >>> print(get_stock_rate( "AAPL"))
    ... 150.12
```

---

