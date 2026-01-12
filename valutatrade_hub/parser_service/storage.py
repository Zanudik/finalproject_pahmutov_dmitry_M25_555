import json
from pathlib import Path
from typing import Dict

from .config import ParserConfig


class RatesStorage:
    """
    Класс для хранения и загрузки курсов валют.

    Поддерживает два файла:
        1. `rates.json` — актуальные курсы валют (snapshot).
        2. `exchange_rates.json` — история всех обновлений.

    Методы обеспечивают атомарную запись через временный файл (.tmp),
    чтобы избежать повреждения данных при сбоях.
    """

    def __init__(self, config: ParserConfig):
        """
        Инициализация.

        Args:
            config (ParserConfig): Конфигурация Parser Service с путями к файлам.
        """
        self.rates_file = Path(config.RATES_FILE_PATH)
        self.history_file = Path(config.HISTORY_FILE_PATH)
        self.rates_file.parent.mkdir(parents=True, exist_ok=True)
        self.history_file.parent.mkdir(parents=True, exist_ok=True)

    def save_rates(self, rates: Dict):
        """
        Сохраняет курсы валют в `rates.json` и добавляет записи
        в историю `exchange_rates.json`.

        Snapshot для rates.json включает:
            - пары валют с rate, timestamp и source
            - last_refresh — время последнего обновления (максимальный timestamp)

        История хранит каждую запись как отдельный словарь:
            - id: "<from>_<to>_<timestamp>"
            - from_currency, to_currency
            - rate
            - timestamp
            - source
            - meta (доп. информация)

        Args:
            rates (Dict): Словарь курсов валют в формате:
                {
                    "BTC_USD": {
                        "rate": 12345.67,
                        "timestamp": "2026-01-12T12:00:00Z",
                        "source": "CoinGecko",
                        "meta": {...}
                    },
                    ...
                }
        """
        # snapshot для rates.json
        snapshot = {"pairs": {}, "last_refresh": None}
        for pair, info in rates.items():
            snapshot["pairs"][pair] = {
                "rate": info["rate"],
                "timestamp": info["timestamp"],
                "source": info["source"],
            }
        snapshot["last_refresh"] = max(info["timestamp"] for info in rates.values())

        tmp_file = self.rates_file.with_suffix(".tmp")
        with tmp_file.open("w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=2)
        tmp_file.replace(self.rates_file)

        # история exchange_rates.json
        history = []
        if self.history_file.exists():
            with self.history_file.open("r", encoding="utf-8") as f:
                try:
                    history = json.load(f)
                except json.JSONDecodeError:
                    history = []

        for pair, info in rates.items():
            record = {
                "id": f"{pair}_{info['timestamp']}",
                "from_currency": pair.split("_")[0],
                "to_currency": pair.split("_")[1],
                "rate": info["rate"],
                "timestamp": info["timestamp"],
                "source": info["source"],
                "meta": info.get("meta", {}),
            }
            history.append(record)

        tmp_file_hist = self.history_file.with_suffix(".tmp")
        with tmp_file_hist.open("w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
        tmp_file_hist.replace(self.history_file)

    def load_rates(self) -> Dict:
        """
        Загружает актуальные курсы из `rates.json`.

        Returns:
            Dict: Словарь курсов в формате:
                {
                    "BTC_USD": {"rate": 12345.67, "timestamp": "...", "source": "..."},
                    ...
                }
            Пустой словарь, если файл отсутствует.
        """
        if not self.rates_file.exists():
            return {}
        with self.rates_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("pairs", {})
