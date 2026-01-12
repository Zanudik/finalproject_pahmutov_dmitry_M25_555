import json
from pathlib import Path
from typing import Dict

from .config import ParserConfig


class RatesStorage:
    def __init__(self, config: ParserConfig):
        self.rates_file = Path(config.RATES_FILE_PATH)
        self.history_file = Path(config.HISTORY_FILE_PATH)
        self.rates_file.parent.mkdir(parents=True, exist_ok=True)
        self.history_file.parent.mkdir(parents=True, exist_ok=True)

    def save_rates(self, rates: Dict):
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
        if not self.rates_file.exists():
            return {}
        with self.rates_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("pairs", {})
