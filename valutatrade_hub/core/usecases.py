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
    """
    Регистрация нового пользователя.

    Создает пользователя с уникальным ID, хеширует пароль и добавляет запись
    в файлы users.json и portfolios.json.

    Args:
        username (str): Имя пользователя (не пустое, уникальное).
        password (str): Пароль (не короче 4 символов).

    Returns:
        str: Сообщение об успешной регистрации.

    Raises:
        ValueError: Если имя пользователя занято или пароль некорректен.
    """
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
    """
    Вход пользователя в систему.

    Проверяет имя пользователя и пароль. Если все верно, устанавливает
    глобальный текущий пользователь.

    Args:
        username (str): Имя пользователя.
        password (str): Пароль.

    Returns:
        str: Сообщение об успешном входе.

    Raises:
        ValueError: Если пользователь не найден или пароль неверный.
    """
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
    """
    Отображение портфеля текущего пользователя.

    Args:
        base (str): Базовая валюта для пересчета стоимости (по умолчанию USD).

    Returns:
        list[str]: Строки с балансом каждой валюты и общей стоимостью.

    Raises:
        PermissionError: Если пользователь не вошел в систему.
        ValueError: Если курс валюты недоступен.
    """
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
    """
    Покупка указанной валюты для текущего пользователя.

    Args:
        currency (str): Код валюты.
        amount (float): Сумма покупки (должна быть > 0).

    Returns:
        str: Сообщение о выполненной покупке.

    Raises:
        PermissionError: Если пользователь не вошел в систему.
        ValueError: Если amount некорректен.
    """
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
    """
    Продажа указанной валюты из портфеля текущего пользователя.

    Args:
        currency (str): Код валюты.
        amount (float): Сумма продажи.

    Returns:
        str: Сообщение о выполненной продаже.

    Raises:
        PermissionError: Если пользователь не вошел в систему.
        ValueError: Если нет кошелька или недостаточно средств.
    """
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
    """
    Получение курса валюты.

    Args:
        from_currency (str): Исходная валюта.
        to_currency (str): Валюта, в которую конвертируем.

    Returns:
        str: Информация о курсе с указанием времени последнего обновления.

    Raises:
        ValueError: Если курс недоступен.
    """
    rate_info = get_rate(from_currency, to_currency)
    if not rate_info:
        raise ValueError("Курс недоступен")

    timestamp = rate_info.get("timestamp", "unknown")

    return (
        f"Курс {from_currency}→{to_currency}: {rate_info['rate']} "
        f"(обновлено: {timestamp})"
    )
