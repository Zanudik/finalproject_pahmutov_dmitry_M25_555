import json
import os

from .settings import SettingsLoader


class DatabaseManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance.settings = SettingsLoader()
        return cls._instance

    def _read_json(self, path):
        if not os.path.exists(path):
            return [] if "rates" not in str(path) else {}
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return [] if "rates" not in str(path) else {}

    def _write_json(self, path, data):
        # Атомарная запись (сначала во временный файл)
        temp_path = str(path) + ".tmp"
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, default=str)
        os.replace(temp_path, path)

    def load_users(self):
        return self._read_json(self.settings.get("USERS_FILE"))

    def save_users(self, data):
        self._write_json(self.settings.get("USERS_FILE"), data)

    def load_portfolios(self):
        return self._read_json(self.settings.get("PORTFOLIOS_FILE"))

    def save_portfolios(self, data):
        self._write_json(self.settings.get("PORTFOLIOS_FILE"), data)

    def load_rates(self):
        data = self._read_json(self.settings.get("RATES_FILE"))
        if not data:
            return {"pairs": {}, "last_refresh": None}
        return data

    def save_rates(self, data):
        self._write_json(self.settings.get("RATES_FILE"), data)
