# ValutaTrade

**ValutaTrade** — консольное приложение на Python для управления портфелем валют и криптовалют.  
Позволяет покупать и продавать валюту, отслеживать курсы через внешние API и хранить историю обновлений.

## Описание проекта

- Пользователь может зарегистрироваться и войти в систему.
- Поддерживаются валюты и криптовалюты: BTC, ETH, SOL, USD, EUR и другие.
- Портфель хранится локально, с актуальными курсами и историей изменений.
- Обновление курсов через Parser Service или вручную.
- Пароли пользователей безопасно хранятся с солью и SHA-256.

## Структура проекта
```text
finalproject_pahmutov_dmitry_M25_555/
│  
├── data/
│    ├── users.json          
│    ├── portfolios.json       
│    ├── rates.json               # локальный кэш для Core Service
│    └── exchange_rates.json      # хранилище Parser Service (исторические данные).json            
├── valutatrade_hub/
│    ├── __init__.py
│    ├── logging_config.py         
│    ├── decorators.py            
│    ├── core/
│    │    ├── __init__.py
│    │    ├── currencies.py         
│    │    ├── exceptions.py         
│    │    ├── models.py           
│    │    ├── usecases.py          
│    │    └── utils.py             
│    ├── infra/
│    │    ├─ __init__.py
│    │    ├── settings.py           
│    │    └── database.py          
│    ├── parser_service/
│    │    ├── __init__.py
│    │    ├── config.py             # конфигурация API и параметров обновления
│    │    ├── api_clients.py        # работа с внешними API
│    │    ├── updater.py            # основной модуль обновления курсов
│    │    ├── storage.py            # операции чтения/записи exchange_rates.json
│    │    └── scheduler.py          # планировщик периодического обновления
│    └── cli/
│         ├─ __init__.py
│         └─ interface.py     
│
├── main.py
├── Makefile
├── poetry.lock
├── pyproject.toml
├── README.md
└── .gitignore               
```

## Установка
```bush
make install
```
## Запуск проекта
```bush
make project
```
## Примеры команд CLI
```text
> register --username testuser --password 12345
Пользователь 'testuser' зарегистрирован (id=1)

> login --username testuser --password 12345
Вы вошли как 'testuser'

> show-portfolio
Портфель пуст

> buy --currency BTC --amount 0.01
Покупка выполнена: 0.0100 BTC

> show-portfolio
- BTC: 0.0100 → 907.01 USD
----------------------------------------
ИТОГО: 907.01 USD

> update-rates
Update completed.

> get-rate --from BTC --to USD
Курс BTC→USD: 90701 (обновлено: 2026-01-12T12:57:03.333902Z)

> show-rates --top 3
Rates from cache (updated at 2026-01-12T12:57:03.333902Z):
+----------+---------+-----------------------------+
| Currency |   Rate  |         Last Updated        |
+----------+---------+-----------------------------+
| BTC_USD  |  90701  | 2026-01-12T12:57:03.333902Z |
| ETH_USD  | 3115.13 | 2026-01-12T12:57:03.333902Z |
| SOL_USD  |  139.76 | 2026-01-12T12:57:03.333902Z |
+----------+---------+-----------------------------+
```

## Parser Service и кэш

Курс валют хранится в data/rates.json

История курсов хранится в data/exchange_rates.json

Parser Service автоматически обновляет курсы через API (CoinGecko, ExchangeRate-API)

Чтобы включить Parser Service, необходимо установить API-ключ::
```bush
export EXCHANGERATE_API_KEY="ВАШ_КЛЮЧ"
```
## Демонстрация работы CLI

## Сценарий 1: Полный цикл пользователя
[![Asciinema demo](https://asciinema.org/a/NbE14M7S82PTGA7O.svg)](https://asciinema.org/a/NbE14M7S82PTGA7O)

## Сценарий 2: Обновление и просмотр курсов
[![Asciinema demo](https://asciinema.org/a/g6rnX0esDBDs1DOE.svg)](https://asciinema.org/a/g6rnX0esDBDs1DOE)

