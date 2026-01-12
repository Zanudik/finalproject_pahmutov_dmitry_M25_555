from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict

import requests

from valutatrade_hub.core.exceptions import ApiRequestError

from .config import ParserConfig


class BaseApiClient(ABC):
    @abstractmethod
    def fetch_rates(self) -> Dict[str, float]:
        pass


class CoinGeckoClient(BaseApiClient):
    def __init__(self, config: ParserConfig):
        self.config = config

    def fetch_rates(self) -> Dict[str, float]:
        ids = ",".join(self.config.CRYPTO_ID_MAP.values())
        params = {"ids": ids, "vs_currencies": self.config.BASE_CURRENCY.lower()}
        url = self.config.COINGECKO_URL

        try:
            resp = requests.get(url, params=params, timeout=self.config.REQUEST_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.RequestException as e:
            raise ApiRequestError(f"CoinGecko request failed: {e}")

        result = {}
        timestamp = datetime.utcnow().isoformat() + "Z"
        for code, cg_id in self.config.CRYPTO_ID_MAP.items():
            if cg_id in data and self.config.BASE_CURRENCY.lower() in data[cg_id]:
                rate = data[cg_id][self.config.BASE_CURRENCY.lower()]
                key = f"{code}_{self.config.BASE_CURRENCY}"
                result[key] = {
                    "rate": rate,
                    "timestamp": timestamp,
                    "source": "CoinGecko",
                    "meta": {"raw_id": cg_id, "status_code": resp.status_code},
                }
        return result


class ExchangeRateApiClient(BaseApiClient):
    def __init__(self, config: ParserConfig):
        self.config = config
        if not config.EXCHANGERATE_API_KEY:
            raise ValueError("EXCHANGERATE_API_KEY not set in environment")

    def fetch_rates(self) -> Dict[str, float]:
        url = (
            f"{self.config.EXCHANGERATE_API_URL}/"
            f"{self.config.EXCHANGERATE_API_KEY}/"
            f"latest/{self.config.BASE_CURRENCY}"
        )
        try:
            resp = requests.get(url, timeout=self.config.REQUEST_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.RequestException as e:
            raise ApiRequestError(f"ExchangeRate-API request failed: {e}")

        if data.get("result") != "success":
            raise ApiRequestError(
                f"ExchangeRate-API error: {data.get('error-type', 'unknown')}"
            )

        timestamp = datetime.utcnow().isoformat() + "Z"
        result = {}
        for code in self.config.FIAT_CURRENCIES:
            if code in data.get("rates", {}):
                rate = data["rates"][code]
                key = f"{code}_{self.config.BASE_CURRENCY}"
                result[key] = {
                    "rate": rate,
                    "timestamp": timestamp,
                    "source": "ExchangeRate-API",
                    "meta": {"status_code": resp.status_code},
                }
        return result
