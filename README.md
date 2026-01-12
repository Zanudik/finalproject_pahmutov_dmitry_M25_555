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
finalproject_pahmutov_dmitry_M25_555/
├─ main.py # Точка входа CLI
├─ Makefile # Команды установки, запуска и линтинга
├─ README.md # Документация проекта
├─ pyproject.toml # Конфигурация Poetry
├─ dist/ # Сборка пакета
├─ logs/ # Логи приложения
│ └─ actions.log
├─ valutatrade_hub/
│ ├─ init.py
│ ├─ cli/ # Команды и интерфейс CLI
│ │ ├─ init.py
│ │ └─ interface.py
│ ├─ core/ # Модели, usecases, утилиты
│ │ ├─ init.py
│ │ ├─ currencies.py
│ │ ├─ exceptions.py
│ │ ├─ models.py
│ │ ├─ usecases.py
│ │ └─ utils.py
│ ├─ decorators.py
│ ├─ infra/ # Настройки и база данных
│ │ ├─ init.py
│ │ ├─ database.py
│ │ └─ settings.py
│ ├─ logging_config.py
│ └─ parser_service/ # Parser Service для обновления курсов
│ ├─ init.py
│ ├─ api_clients.py # API-клиенты
│ ├─ config.py # Настройки Parser Service
│ ├─ scheduler.py # Планировщик обновлений
│ ├─ storage.py # Хранение и кэш курсов
│ └─ updater.py # Логика обновления курсов
└─ data/
├─ users.json # Пользователи
├─ portfolios.json # Портфели пользователей
└─ rates.json # Кэш курсов валют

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

Для работы сервиса нужен API-ключ:
```bush
export EXCHANGERATE_API_KEY="ВАШ_КЛЮЧ"
```
## Демонстрация работы CLI