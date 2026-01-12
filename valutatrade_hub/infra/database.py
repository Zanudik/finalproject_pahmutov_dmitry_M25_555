import json
import os

from .settings import SettingsLoader


class DatabaseManager:
    """
    Синглтон для работы с локальной базой данных в формате JSON.

    Обеспечивает загрузку и сохранение пользователей, портфелей и курсов валют.
    Поддерживает атомарную запись через временный файл (.tmp).

    Attributes:
        settings (SettingsLoader): Конфигурация путей к JSON-файлам.
    """
    _instance = None

    def __new__(cls):
        """
        Реализует паттерн Singleton, создавая только один экземпляр DatabaseManager.
        """
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance.settings = SettingsLoader()
        return cls._instance

    def _read_json(self, path):
        """
        Загружает данные из JSON-файла.

        Args:
            path (str | Path): Путь к JSON-файлу.

        Returns:
            dict | list: Содержимое файла. Если файл пустой или не существует:
                - {} для rates.json
                - [] для остальных файлов
        """
        if not os.path.exists(path):
            return [] if "rates" not in str(path) else {}
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return [] if "rates" not in str(path) else {}

    def _write_json(self, path, data):
        """
        Сохраняет данные в JSON-файл атомарно (через временный файл).

        Args:
            path (str | Path): Путь к файлу.
            data (Any): Данные для сохранения.
        """
        temp_path = str(path) + ".tmp"
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, default=str)
        os.replace(temp_path, path)

    def load_users(self):
        """
        Загружает список пользователей из файла USERS_FILE.

        Returns:
            list[dict]: Список пользователей.
        """
        return self._read_json(self.settings.get("USERS_FILE"))

    def save_users(self, data):
        """
        Сохраняет список пользователей в файл USERS_FILE.

        Args:
            data (list[dict]): Список пользователей.
        """
        self._write_json(self.settings.get("USERS_FILE"), data)

    def load_portfolios(self):
        """
        Загружает данные портфелей пользователей из PORTFOLIOS_FILE.

        Returns:
            list[dict]: Список портфелей.
        """
        return self._read_json(self.settings.get("PORTFOLIOS_FILE"))

    def save_portfolios(self, data):
        """
        Сохраняет данные портфелей пользователей в PORTFOLIOS_FILE.

        Args:
            data (list[dict]): Данные портфелей.
        """
        self._write_json(self.settings.get("PORTFOLIOS_FILE"), data)

    def load_rates(self):
        """
        Загружает кэш курсов валют из RATES_FILE.

        Returns:
            dict: Словарь с парами валют и временем последнего обновления.
                  Если файл пустой, возвращает {"pairs": {}, "last_refresh": None}.
        """
        data = self._read_json(self.settings.get("RATES_FILE"))
        if not data:
            return {"pairs": {}, "last_refresh": None}
        return data

    def save_rates(self, data):
        """
        Сохраняет кэш курсов валют в RATES_FILE.

        Args:
            data (dict): Данные курсов валют.
        """
        self._write_json(self.settings.get("RATES_FILE"), data)
