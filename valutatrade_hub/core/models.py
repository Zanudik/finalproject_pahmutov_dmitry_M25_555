import hashlib
import secrets
from datetime import datetime


class User:
    """
    Класс пользователя.

    Attributes:
        _user_id (int): Уникальный идентификатор пользователя.
        _username (str): Имя пользователя.
        _hashed_password (str): Хеш пароля с солью.
        _salt (str): Соль для хеширования пароля.
        _registration_date (datetime): Дата регистрации пользователя.
    """

    def __init__(
        self,
        user_id: int,
        username: str,
        hashed_password: str,
        salt: str,
        registration_date: datetime,
    ):
        """
        Инициализация пользователя.

        Args:
            user_id (int): Идентификатор пользователя.
            username (str): Имя пользователя (не пустое).
            hashed_password (str): Хеш пароля.
            salt (str): Соль для хеширования пароля.
            registration_date (datetime): Дата регистрации.
        """
        if not username:
            raise ValueError("Имя пользователя не может быть пустым")

        self._user_id = user_id
        self._username = username
        self._hashed_password = hashed_password
        self._salt = salt
        self._registration_date = registration_date

    @staticmethod
    def _hash_password(password: str, salt: str) -> str:
        """
        Хеширует пароль с солью.

        Args:
            password (str): Пароль.
            salt (str): Соль.

        Returns:
            str: Хеш пароля.
        """
        return hashlib.sha256((password + salt).encode()).hexdigest()

    @classmethod
    def create_new(cls, user_id: int, username: str, password: str) -> "User":
        """
        Создает нового пользователя с автоматически сгенерированной солью и хешем.

        Args:
            user_id (int): Идентификатор пользователя.
            username (str): Имя пользователя.
            password (str): Пароль (не короче 4 символов).

        Returns:
            User: Экземпляр пользователя.
        """
        if len(password) < 4:
            raise ValueError("Пароль должен быть не короче 4 символов")

        salt = secrets.token_hex(8)
        hashed = cls._hash_password(password, salt)

        return cls(
            user_id=user_id,
            username=username,
            hashed_password=hashed,
            salt=salt,
            registration_date=datetime.utcnow(),
        )

    def verify_password(self, password: str) -> bool:
        """
        Проверяет соответствие пароля сохраненному хешу.

        Args:
            password (str): Пароль для проверки.

        Returns:
            bool: True, если пароль верный, иначе False.
        """
        return self._hashed_password == self._hash_password(password, self._salt)

    def change_password(self, new_password: str) -> None:
        """
        Изменяет пароль пользователя, генерируя новую соль и хеш.

        Args:
            new_password (str): Новый пароль (не короче 4 символов).
        """
        if len(new_password) < 4:
            raise ValueError("Пароль должен быть не короче 4 символов")

        self._salt = secrets.token_hex(8)
        self._hashed_password = self._hash_password(new_password, self._salt)

    def get_user_info(self) -> dict:
        """
        Получение информации о пользователе без пароля.

        Returns:
            dict: Словарь с user_id, username и registration_date.
        """
        return {
            "user_id": self._user_id,
            "username": self._username,
            "registration_date": self._registration_date.isoformat(),
        }

    @property
    def user_id(self) -> int:
        """Возвращает идентификатор пользователя."""
        return self._user_id

    @property
    def username(self) -> str:
        """Возвращает имя пользователя."""
        return self._username


class Wallet:
    """
    Класс кошелька для одной валюты.

    Attributes:
        currency_code (str): Код валюты.
        _balance (float): Баланс кошелька (неотрицательный).
    """

    def __init__(self, currency_code: str, balance: float = 0.0):
        """
        Инициализация кошелька.

        Args:
            currency_code (str): Код валюты.
            balance (float): Начальный баланс (по умолчанию 0.0).
        """
        if not currency_code:
            raise ValueError("currency_code не может быть пустым")

        self.currency_code = currency_code.upper()
        self._balance = 0.0
        self.balance = balance

    @property
    def balance(self) -> float:
        """Возвращает текущий баланс."""
        return self._balance

    @balance.setter
    def balance(self, value: float) -> None:
        """
        Устанавливает баланс кошелька.

        Args:
            value (float): Новый баланс (должен быть >= 0 и числом).
        """
        if not isinstance(value, (int, float)):
            raise TypeError("Баланс должен быть числом")
        if value < 0:
            raise ValueError("Баланс не может быть отрицательным")
        self._balance = float(value)

    def deposit(self, amount: float) -> None:
        """
        Пополнение кошелька.

        Args:
            amount (float): Сумма для внесения (положительная).
        """
        if amount <= 0:
            raise ValueError("Сумма должна быть положительной")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        """
        Снятие с кошелька.

        Args:
            amount (float): Сумма для снятия (положительная и <= balance).
        """
        if amount <= 0:
            raise ValueError("Сумма должна быть положительной")
        if amount > self._balance:
            raise ValueError("Недостаточно средств")
        self._balance -= amount

    def get_balance_info(self) -> str:
        """
        Получение текстовой информации о балансе.

        Returns:
            str: Пример "USD: 100.0000"
        """
        return f"{self.currency_code}: {self._balance:.4f}"


class Portfolio:
    """
    Портфель пользователя, содержащий несколько кошельков.

    Attributes:
        _user_id (int): Идентификатор пользователя.
        _wallets (dict[str, Wallet]): Словарь кошельков по коду валюты.
    """

    def __init__(self, user_id: int, wallets: dict[str, Wallet] | None = None):
        """
        Инициализация портфеля.

        Args:
            user_id (int): Идентификатор пользователя.
            wallets (dict[str, Wallet] | None): Словарь кошельков (по умолчанию пустой).
        """
        self._user_id = user_id
        self._wallets: dict[str, Wallet] = wallets or {}

    @property
    def wallets(self) -> dict[str, Wallet]:
        """Возвращает копию словаря кошельков."""
        return self._wallets.copy()

    def add_currency(self, currency_code: str) -> Wallet:
        """
        Добавляет валюту в портфель, если её ещё нет.

        Args:
            currency_code (str): Код валюты.

        Returns:
            Wallet: Существующий или новый кошелек.
        """
        currency_code = currency_code.upper()
        if currency_code in self._wallets:
            return self._wallets[currency_code]
        wallet = Wallet(currency_code)
        self._wallets[currency_code] = wallet
        return wallet

    def get_wallet(self, currency_code: str) -> Wallet | None:
        """
        Получает кошелек по коду валюты.

        Args:
            currency_code (str): Код валюты.

        Returns:
            Wallet | None: Кошелек, если найден, иначе None.
        """
        return self._wallets.get(currency_code.upper())

    def get_total_value(self, base_currency: str = "USD") -> float:
        """
        Считает общую стоимость всех кошельков в базовой валюте.

        Args:
            base_currency (str): Код базовой валюты (по умолчанию USD).

        Returns:
            float: Общая стоимость портфеля.

        Raises:
            ValueError: Если неизвестная базовая валюта.
        """
        exchange_rates = {
            "USD": 1.0,
            "EUR": 1.07,
            "BTC": 59300.0,
            "ETH": 3720.0,
        }

        if base_currency not in exchange_rates:
            raise ValueError(f"Неизвестная базовая валюта '{base_currency}'")

        total = 0.0
        for wallet in self._wallets.values():
            rate = exchange_rates.get(wallet.currency_code)
            if rate:
                total += wallet.balance * rate

        return total
