from abc import ABC, abstractmethod
from typing import Dict

from valutatrade_hub.core.exceptions import CurrencyNotFoundError


class Currency(ABC):
    """
    Абстрактная базовая валюта.

    Задаёт контракт для всех типов валют и проверяет корректность имени и кода валюты.

    Attributes:
        name (str): Название валюты.
        code (str): Символьный код валюты (2–5 заглавных букв).
    """

    def __init__(self, name: str, code: str) -> None:
        """
        Инициализация валюты с проверкой корректности имени и кода.

        Args:
            name (str): Название валюты.
            code (str): Символьный код валюты.

        Raises:
            ValueError: Если name пустой или не строка,
                        либо code не соответствует требованиям
                        (2–5 заглавных букв, без пробелов).
        """
        if not name or not isinstance(name, str):
            raise ValueError("Currency name must be a non-empty string")

        if not code.isupper() or not (2 <= len(code) <= 5) or " " in code:
            raise ValueError("Currency code must be 2–5 uppercase characters")

        self.name = name
        self.code = code

    @abstractmethod
    def get_display_info(self) -> str:
        """
        Возвращает строковое представление валюты для отображения.

        Returns:
            str: Информация о валюте в удобном формате.
        """
        pass


class FiatCurrency(Currency):
    """
    Класс для фиатной валюты (например, USD, EUR).

    Attributes:
        name (str): Название валюты.
        code (str): Символьный код валюты.
        issuing_country (str): Страна-эмитент валюты.
    """
    def __init__(self, name: str, code: str, issuing_country: str) -> None:
        """
        Инициализация фиатной валюты.

        Args:
            name (str): Название валюты.
            code (str): Символьный код валюты.
            issuing_country (str): Страна-эмитент валюты.
        """
        super().__init__(name, code)
        self.issuing_country = issuing_country

    def get_display_info(self) -> str:
        """
        Возвращает строку с информацией о фиатной валюте.

        Returns:
            str: Пример — "[FIAT] USD — US Dollar (Issuing: United States)".
        """
        return f"[FIAT] {self.code} — {self.name} (Issuing: {self.issuing_country})"


class CryptoCurrency(Currency):
    """
    Класс для криптовалюты (например, BTC, ETH).

    Attributes:
        name (str): Название криптовалюты.
        code (str): Символьный код криптовалюты.
        algorithm (str): Алгоритм майнинга или консенсуса.
        market_cap (float): Рыночная капитализация в долларах США.
    """
    def __init__(
        self,
        name: str,
        code: str,
        algorithm: str,
        market_cap: float,
    ) -> None:
        """
        Инициализация криптовалюты.

        Args:
            name (str): Название криптовалюты.
            code (str): Символьный код криптовалюты.
            algorithm (str): Алгоритм консенсуса/майнинга.
            market_cap (float): Рыночная капитализация.
        """
        super().__init__(name, code)
        self.algorithm = algorithm
        self.market_cap = market_cap

    def get_display_info(self) -> str:
        """
        Возвращает строку с информацией о криптовалюте.

        Returns:
            str: Пример — "[CRYPTO] BTC — Bitcoin (Algo: SHA-256, MCAP: 1.12e+12)".
        """
        return (
            f"[CRYPTO] {self.code} — {self.name} "
            f"(Algo: {self.algorithm}, MCAP: {self.market_cap:.2e})"
        )


# Регистрация всех валют в проекте
_CURRENCY_REGISTRY: Dict[str, Currency] = {
    "USD": FiatCurrency("US Dollar", "USD", "United States"),
    "EUR": FiatCurrency("Euro", "EUR", "Eurozone"),
    "BTC": CryptoCurrency("Bitcoin", "BTC", "SHA-256", 1.12e12),
    "ETH": CryptoCurrency("Ethereum", "ETH", "Ethash", 4.2e11),
}


def get_currency(code: str) -> Currency:
    """
    Получение объекта Currency по его коду.

    Args:
        code (str): Символьный код валюты (например, 'USD', 'BTC').

    Raises:
        CurrencyNotFoundError: Если валюта с указанным кодом не зарегистрирована.

    Returns:
        Currency: Экземпляр класса FiatCurrency или CryptoCurrency.
    """
    code = code.upper()
    if code not in _CURRENCY_REGISTRY:
        raise CurrencyNotFoundError(code)
    return _CURRENCY_REGISTRY[code]
