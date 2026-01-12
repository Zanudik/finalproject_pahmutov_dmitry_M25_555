import json
import logging
import shlex
from pathlib import Path

from prettytable import PrettyTable

from valutatrade_hub.core import usecases
from valutatrade_hub.core.exceptions import (
    ApiRequestError,
    CurrencyNotFoundError,
    InsufficientFundsError,
)
from valutatrade_hub.parser_service.api_clients import (
    CoinGeckoClient,
    ExchangeRateApiClient,
)
from valutatrade_hub.parser_service.config import ParserConfig
from valutatrade_hub.parser_service.storage import RatesStorage
from valutatrade_hub.parser_service.updater import RatesUpdater

RATES_FILE = Path("data/rates.json")

def show_rates_cli(args):
    """
    Выводит список курсов валют из локального кеша.

    Args:
        args (List[str]): Список аргументов командной строки.
            Поддерживаемые опции:
                --currency <код>  — фильтровать по конкретной валюте.
                --top <N>        — показать N самых дорогих валют.
                --base <валюта>  — изменить базовую валюту.
    """
    currency_filter = None
    top_n = None
    base_currency = None

    if "--currency" in args:
        currency_filter = args[args.index("--currency") + 1].upper()
    if "--top" in args:
        top_n = int(args[args.index("--top") + 1])
    if "--base" in args:
        base_currency = args[args.index("--base") + 1].upper()

    if not RATES_FILE.exists():
        print(
            "Локальный кеш курсов пуст. "
            "Выполните 'update-rates', чтобы загрузить данные."
        )
        return

    with open(RATES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    rates = data.get("pairs", {})
    last_refresh = data.get("last_refresh", "unknown")

    filtered_rates = []
    for key, val in rates.items():
        code, base = key.split("_")
        if currency_filter and code != currency_filter:
            continue
        if base_currency and base != base_currency:
            continue
        filtered_rates.append((key, val["rate"], val["timestamp"]))

    if currency_filter and not filtered_rates:
        print(f"Курс для '{currency_filter}' не найден в кеше.")
        return

    if top_n:
        filtered_rates.sort(key=lambda x: x[1], reverse=True)
        filtered_rates = filtered_rates[:top_n]
    else:
        filtered_rates.sort(key=lambda x: x[0])

    table = PrettyTable()
    table.field_names = ["Currency", "Rate", "Last Updated"]
    for key, rate, ts in filtered_rates:
        table.add_row([key, rate, ts])

    print(f"Rates from cache (updated at {last_refresh}):")
    print(table)


def main_cli():
    """
    Основной цикл CLI для ValutaTrade.
    Обрабатывает команды пользователя и вызывает соответствующие usecases.
    Поддерживаемые команды:
        - register / login
        - show-portfolio
        - buy / sell
        - get-rate
        - show-rates
        - update-rates
        - help
        - exit / quit
    """
    print(
        "ValutaTrade CLI. Введите команду или exit. "
        "Используйте help для вывода доступных комманд."
    )

    COMMANDS_HELP = {
        "help": "Показать список доступных команд",
        "register --username <имя> --password <пароль>": "Регистрация нового пользователя",
        "login --username <имя> --password <пароль>": "Вход пользователя",
        "show-portfolio [--base <валюта>]": (
        "Показать портфель пользователя в выбранной валюте "
        "(по умолчанию USD)"
        ),
        "buy --currency <код> --amount <сумма>": "Купить указанную валюту",
        "sell --currency <код> --amount <сумма>": "Продать указанную валюту",
        "get-rate --from <валюта> --to <валюта>": "Получить курс одной валюты к другой",
        "show-rates [--currency <код>] [--top <N>] [--base <валюта>]": (
            "Показать список актуальных курсов из локального кеша. "
            "Опционально фильтровать по валюте (--currency), "
            "показать N самых дорогих (--top) или изменить базовую валюту (--base)"
        ),
        "update-rates [--source <источник>]": (
            "Обновить курсы валют с внешних API. "
            "Источник: coingecko или exchangerate. По умолчанию обновляются все."
        ),
        "exit / quit": "Выйти из CLI",
    }

    while True:
        try:
            raw = input("> ").strip()
            if raw in ("exit", "quit"):
                break

            args = shlex.split(raw)
            if not args:
                continue
            command = args[0]

            if command == "help":
                print("Доступные команды:")
                for k, v in COMMANDS_HELP.items():
                    print(f"  {k}: {v}")
                continue

            if command == "register":
                u = args[args.index("--username") + 1]
                p = args[args.index("--password") + 1]
                print(usecases.register(u, p))

            elif command == "login":
                u = args[args.index("--username") + 1]
                p = args[args.index("--password") + 1]
                print(usecases.login(u, p))

            elif command == "show-portfolio":
                base = "USD"
                if "--base" in args:
                    base = args[args.index("--base") + 1]
                for line in usecases.show_portfolio(base):
                    print(line)

            elif command == "buy":
                c = args[args.index("--currency") + 1]
                a = float(args[args.index("--amount") + 1])
                print(usecases.buy(c, a))

            elif command == "sell":
                c = args[args.index("--currency") + 1]
                a = float(args[args.index("--amount") + 1])
                print(usecases.sell(c, a))

            elif command == "get-rate":
                f = args[args.index("--from") + 1]
                t = args[args.index("--to") + 1]
                print(usecases.get_currency_rate(f, t))

            elif command == "show-rates":
                show_rates_cli(args)

            elif command == "update-rates":
                source = "all"
                if "--source" in args:
                    source = args[args.index("--source") + 1]
                cmd_update_rates(source)

            else:
                print("Неизвестная команда. Введите 'help' для списка команд.")

        except Exception as e:
            print(f"Ошибка: {e}")



def handle_error(exc: Exception) -> None:
    """
    Универсальная обработка исключений usecases и API.

    Args:
        exc (Exception): Объект исключения.
    """
    if isinstance(exc, InsufficientFundsError):
        print(str(exc))
    elif isinstance(exc, CurrencyNotFoundError):
        print(f"{exc}. Используйте help get-rate для списка валют.")
    elif isinstance(exc, ApiRequestError):
        print(f"{exc}. Попробуйте позже.")
    else:
        raise exc


logger = logging.getLogger(__name__)

def cmd_update_rates(source: str = "all"):
    """
    Запуск обновления курсов валют через Parser Service.

    Args:
        source (str): Источник данных. Возможные значения:
            - 'all' — все доступные источники (CoinGecko + ExchangeRate-API)
            - 'coingecko' — только CoinGecko
            - 'exchangerate' — только ExchangeRate-API
    """
    config = ParserConfig()
    storage = RatesStorage(config)
    clients = []

    if source in ("all", "coingecko"):
        clients.append(CoinGeckoClient(config))
    if source in ("all", "exchangerate"):
        clients.append(ExchangeRateApiClient(config))

    updater = RatesUpdater(clients, storage)
    try:
        updater.run_update()
    except ApiRequestError as e:
        logger.error(f"API request failed: {e}")
        print(f"Update failed: {e}")
    else:
        print("Update completed.")
