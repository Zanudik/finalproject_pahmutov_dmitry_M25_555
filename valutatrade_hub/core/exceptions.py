class InsufficientFundsError(Exception):
    """
    Исключение, возникающее при попытке списания суммы, превышающей доступный баланс.

    Attributes:
        available (float): Доступный баланс.
        required (float): Сумма, необходимая для операции.
        code (str): Код валюты, в которой проверяется баланс.
    """
    def __init__(self, available: float, required: float, code: str) -> None:
        """
        Инициализация ошибки недостатка средств.

        Args:
            available (float): Доступный баланс.
            required (float): Требуемая сумма для операции.
            code (str): Код валюты.

        Example:
            raise InsufficientFundsError(50.0, 100.0, "USD")
        """
        super().__init__(
            f"Недостаточно средств: доступно {available} {code}, "
            f"требуется {required} {code}"
        )


class CurrencyNotFoundError(Exception):
    """
    Исключение, возникающее при обращении к неизвестной валюте.

    Attributes:
        code (str): Код валюты, которая не найдена.
    """
    def __init__(self, code: str) -> None:
        """
        Инициализация ошибки неизвестной валюты.

        Args:
            code (str): Символьный код валюты, не зарегистрированной в системе.

        Example:
            raise CurrencyNotFoundError("ABC")
        """
        super().__init__(f"Неизвестная валюта '{code}'")
        self.code = code


class ApiRequestError(Exception):
    """
    Исключение для ошибок при обращении к внешнему API.

    Attributes:
        reason (str): Подробное описание причины ошибки.
    """
    def __init__(self, reason: str) -> None:
        """
        Инициализация ошибки API.

        Args:
            reason (str): Причина ошибки при запросе к внешнему API.

        Example:
            raise ApiRequestError("Timeout while fetching rates")
        """
        super().__init__(f"Ошибка при обращении к внешнему API: {reason}")
