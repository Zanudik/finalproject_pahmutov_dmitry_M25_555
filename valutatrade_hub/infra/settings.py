import tomllib
from pathlib import Path
from typing import Any


class SettingsLoader:
    """
    Singleton для загрузки конфигурации проекта из pyproject.toml.

    Конфигурация читается из секции [tool.valutatrade], если она присутствует.
    Поддерживает значения по умолчанию для всех ключей.

    Attributes:
        _config (dict): Словарь с загруженными настройками.
    """
    _instance = None

    def __new__(cls):
        """
        Реализует паттерн Singleton. Создаёт единственный экземпляр класса.
        При первом создании автоматически загружает конфигурацию.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self) -> None:
        """
        Загружает настройки из pyproject.toml.

        Если файл или секция [tool.valutatrade] отсутствует,
        используются значения по умолчанию:
            - DATA_PATH: "data"
            - RATES_TTL_SECONDS: 3600
            - BASE_CURRENCY: "USD"
            - LOG_FORMAT: "text"
            - LOG_PATH: "logs/actions.log"
        """
        pyproject = Path("pyproject.toml")
        data = {}

        if pyproject.exists():
            with pyproject.open("rb") as f:
                toml_data = tomllib.load(f)
                data = toml_data.get("tool", {}).get("valutatrade", {})

        self._config = {
            "DATA_PATH": data.get("data_path", "data"),
            "RATES_TTL_SECONDS": data.get("rates_ttl", 3600),
            "BASE_CURRENCY": data.get("base_currency", "USD"),
            "LOG_FORMAT": data.get("log_format", "text"),
            "LOG_PATH": data.get("log_path", "logs/actions.log"),
        }

    def get(self, key: str, default: Any = None) -> Any:
        """
        Возвращает значение настройки по ключу.

        Args:
            key (str): Ключ настройки.
            default (Any, optional): Значение по умолчанию,
            если ключ отсутствует. По умолчанию None.

        Returns:
            Any: Значение настройки или default.
        """
        return self._config.get(key, default)

    def reload(self) -> None:
        """
        Перезагружает конфигурацию из pyproject.toml.
        Используется, если файл настроек был изменен во время работы программы.
        """
        self._load()
