import tomllib
from pathlib import Path
from typing import Any


class SettingsLoader:
    """
    Singleton через __new__ — самый читаемый и простой вариант
    для конфигурационного объекта без сложного состояния.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self) -> None:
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
        return self._config.get(key, default)

    def reload(self) -> None:
        self._load()
