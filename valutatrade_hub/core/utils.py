import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from valutatrade_hub.core.currencies import get_currency
from valutatrade_hub.core.exceptions import InsufficientFundsError
from valutatrade_hub.decorators import log_action

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

USERS_FILE = DATA_DIR / "users.json"
PORTFOLIOS_FILE = DATA_DIR / "portfolios.json"
RATES_FILE = DATA_DIR / "rates.json"
EXCHANGE_RATES_FILE = Path("data/exchange_rates.json")


def load_json(path: Path):
    """
    Загружает JSON из файла.

    Args:
        path (Path): Путь к файлу JSON.

    Returns:
        dict | list | None: Данные из JSON файла, None если файл пуст.

    Raises:
        ValueError: Если файл пуст или содержит некорректный JSON.
    """
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return None
            return json.loads(content)
    except json.JSONDecodeError:
        raise ValueError(f"Файл {path.name} пуст или содержит некорректный JSON")


def save_json(path: Path, data) -> None:
    """
    Сохраняет данные в файл в формате JSON.

    Args:
        path (Path): Путь к файлу.
        data (any): Данные для записи.
    """
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_next_user_id(users: list[dict]) -> int:
    """
    Получает следующий уникальный user_id для нового пользователя.

    Args:
        users (list[dict]): Список существующих пользователей.

    Returns:
        int: Новый уникальный идентификатор пользователя.
    """
    if not users:
        return 1
    return max(u["user_id"] for u in users) + 1


def get_rate(from_currency: str, to_currency: str) -> dict | None:
    """
    Получает курс валюты из локального кеша, если данные актуальны.

    Args:
        from_currency (str): Исходная валюта.
        to_currency (str): Валюта для конвертации.

    Returns:
        dict | None: Информация о курсе (rate, timestamp, source), или None,
                     если курс устарел (>5 минут) или отсутствует.
    """
    data = load_json(RATES_FILE)
    if not data:
        return None

    pairs = data.get("pairs", {})
    key = f"{from_currency}_{to_currency}"
    rate_info = pairs.get(key)

    if not rate_info:
        return None

    ts = rate_info.get("timestamp")
    if not ts:
        return None

    updated_at = datetime.fromisoformat(ts.replace("Z", "+00:00"))

    if datetime.now(timezone.utc) - updated_at > timedelta(minutes=5):
        return None

    return rate_info


@log_action("BUY")
def buy(user, currency_code: str, amount: float) -> None:
    """
    Совершает покупку указанной валюты для пользователя.

    Args:
        user (User): Текущий пользователь.
        currency_code (str): Код валюты.
        amount (float): Сумма покупки (должна быть >0).

    Raises:
        ValueError: Если сумма <= 0.
    """
    if amount <= 0:
        raise ValueError("Amount must be positive")

    currency = get_currency(currency_code)
    wallet = user.portfolio.wallet
    wallet.deposit(currency.code, amount)


@log_action("SELL")
def sell(user, currency_code: str, amount: float) -> None:
    """
    Совершает продажу указанной валюты из портфеля пользователя.

    Args:
        user (User): Текущий пользователь.
        currency_code (str): Код валюты.
        amount (float): Сумма продажи.

    Raises:
        ValueError: Если сумма <= 0.
        InsufficientFundsError: Если на кошельке недостаточно средств.
    """
    if amount <= 0:
        raise ValueError("Amount must be positive")

    currency = get_currency(currency_code)
    wallet = user.portfolio.wallet

    available = wallet.get_balance(currency.code)
    if amount > available:
        raise InsufficientFundsError(available, amount, currency.code)

    wallet.withdraw(currency.code, amount)
