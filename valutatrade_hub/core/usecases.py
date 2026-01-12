from datetime import datetime

from valutatrade_hub.core.models import User
from valutatrade_hub.core.utils import (
    PORTFOLIOS_FILE,
    USERS_FILE,
    get_next_user_id,
    get_rate,
    load_json,
    save_json,
)

_current_user: User | None = None

def register(username: str, password: str) -> str:
    users = load_json(USERS_FILE) or []

    if any(u["username"] == username for u in users):
        raise ValueError(f"Имя пользователя '{username}' уже занято")

    user_id = get_next_user_id(users)
    user = User.create_new(user_id, username, password)

    users.append(
        {
            "user_id": user.user_id,
            "username": user.username,
            "hashed_password": user._hashed_password,
            "salt": user._salt,
            "registration_date": user._registration_date.isoformat(),
        }
    )
    save_json(USERS_FILE, users)

    portfolios = load_json(PORTFOLIOS_FILE) or []
    portfolios.append({"user_id": user_id, "wallets": {}})
    save_json(PORTFOLIOS_FILE, portfolios)

    return f"Пользователь '{username}' зарегистрирован (id={user_id})"


def login(username: str, password: str) -> str:
    global _current_user

    users = load_json(USERS_FILE) or []
    user_data = next((u for u in users if u["username"] == username), None)

    if not user_data:
        raise ValueError(f"Пользователь '{username}' не найден")

    user = User(
        user_id=user_data["user_id"],
        username=user_data["username"],
        hashed_password=user_data["hashed_password"],
        salt=user_data["salt"],
        registration_date=datetime.fromisoformat(user_data["registration_date"]),
    )

    if not user.verify_password(password):
        raise ValueError("Неверный пароль")

    _current_user = user
    return f"Вы вошли как '{username}'"


def show_portfolio(base: str = "USD") -> list[str]:
    if not _current_user:
        raise PermissionError("Сначала выполните login")

    portfolios = load_json(PORTFOLIOS_FILE)
    data = next(p for p in portfolios if p["user_id"] == _current_user.user_id)

    if not data["wallets"]:
        return ["Портфель пуст"]

    lines = []
    total = 0.0

    for code, wallet_data in data["wallets"].items():
        balance = wallet_data["balance"]
        rate_info = get_rate(code, base)
        if not rate_info:
            raise ValueError(f"Не удалось получить курс для {code}→{base}")

        value = balance * rate_info["rate"]
        total += value
        lines.append(f"- {code}: {balance:.4f} → {value:.2f} {base}")

    lines.append("-" * 40)
    lines.append(f"ИТОГО: {total:.2f} {base}")
    return lines


def buy(currency: str, amount: float) -> str:
    if not _current_user:
        raise PermissionError("Сначала выполните login")

    if amount <= 0:
        raise ValueError("'amount' должен быть положительным числом")

    portfolios = load_json(PORTFOLIOS_FILE)
    portfolio = next(p for p in portfolios if p["user_id"] == _current_user.user_id)

    wallets = portfolio["wallets"]
    wallet = wallets.setdefault(currency, {"balance": 0.0})

    wallet["balance"] += amount
    save_json(PORTFOLIOS_FILE, portfolios)

    return f"Покупка выполнена: {amount:.4f} {currency}"


def sell(currency: str, amount: float) -> str:
    if not _current_user:
        raise PermissionError("Сначала выполните login")

    portfolios = load_json(PORTFOLIOS_FILE)
    portfolio = next(p for p in portfolios if p["user_id"] == _current_user.user_id)

    wallets = portfolio["wallets"]
    if currency not in wallets:
        raise ValueError(f"У вас нет кошелька '{currency}'")

    if wallets[currency]["balance"] < amount:
        raise ValueError("Недостаточно средств")

    wallets[currency]["balance"] -= amount
    save_json(PORTFOLIOS_FILE, portfolios)

    return f"Продажа выполнена: {amount:.4f} {currency}"


def get_currency_rate(from_currency: str, to_currency: str) -> str:
    rate_info = get_rate(from_currency, to_currency)
    if not rate_info:
        raise ValueError("Курс недоступен")

    timestamp = rate_info.get("timestamp", "unknown")

    return (
        f"Курс {from_currency}→{to_currency}: {rate_info['rate']} "
        f"(обновлено: {timestamp})"
    )

