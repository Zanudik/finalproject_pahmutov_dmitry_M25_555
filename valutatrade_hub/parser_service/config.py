from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict

import requests

from valutatrade_hub.core.exceptions import ApiRequestError

from .config import ParserConfig


class BaseApiClient(ABC):
    """
    Абстрактный базовый класс для всех API-клиентов.

    Определяет контракт для получения курсов валют.
    Все клиенты должны реализовать метод `fetch_rates`.
    """

    @abstractmethod
    def fetch_rates(self) -> Dict[str, dict]:
        """
        Получить актуальные курсы валют.

        Returns:
            dict: Словарь вида:
                {
                    "BTC_USD": {
                        "rate": 90598,
                        "timestamp": "2026-01-12T12:00:00Z",
                        "source": "CoinGecko",
                        "meta": {...}
                    },
                    ...
                }

        Raises:
            ApiRequestError: В случае ошибки при обращении к API.
        """
        pass


class CoinGeckoClient(BaseApiClient):
    """
    API-клиент для CoinGecko.

    Использует CRYPTO_ID_MAP из конфигурации для определения криптовалют.
    """

    def __init__(self, config: ParserConfig):
        """
        Args:
            config (ParserConfig): Конфигурация с параметрами API и валют.
        """
        self.config = config

    def fetch_rates(self) -> Dict[str, dict]:
        """
        Получить актуальные курсы криптовалют с CoinGecko.

        Returns:
            dict: Словарь с курсами криптовалют в формате BaseApiClient.

        Raises:
            ApiRequestError: При ошибках HTTP, таймауте или некорректном JSON.
        """
        ids = ",".join(self.config.CRYPTO_ID_MAP.values())
        params = {"ids": ids, "vs_currencies": self.config.BASE_CURRENCY.lower()}
        url = self.config.COINGECKO_URL

        try:
            resp = requests.get(url, params=params, timeout=self.config.REQUEST_TIMEOUT)
            resp.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ApiRequestError(f"CoinGecko request failed: {e}")

        if resp.status_code == 401:
            raise ApiRequestError("CoinGecko: Unauthorized (401)")
        elif resp.status_code == 429:
            raise ApiRequestError("CoinGecko: Too Many Requests (429)")
        elif resp.status_code >= 400:
            raise ApiRequestError(f"CoinGecko: HTTP {resp.status_code}")

        try:
            data = resp.json()
        except ValueError:
            raise ApiRequestError("CoinGecko: invalid JSON response")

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
    """
    API-клиент для ExchangeRate-API.

    Требует наличия API-ключа в конфигурации.
    """

    def __init__(self, config: ParserConfig):
        """
        Args:
            config (ParserConfig): Конфигурация с параметрами API и валют.

        Raises:
            ValueError: Если ключ EXCHANGERATE_API_KEY не указан.
        """
        self.config = config
        if not config.EXCHANGERATE_API_KEY:
            raise ValueError("EXCHANGERATE_API_KEY not set in environment")

    def fetch_rates(self) -> Dict[str, dict]:
        """
        Получить актуальные курсы фиатных валют с ExchangeRate-API.

        Returns:
            dict: Словарь с курсами валют в формате BaseApiClient.

        Raises:
            ApiRequestError: При ошибках HTTP, таймауте или некорректном JSON.
        """
        url = (
            f"{self.config.EXCHANGERATE_API_URL}/"
            f"{self.config.EXCHANGERATE_API_KEY}/"
            f"latest/{self.config.BASE_CURRENCY}"
        )
        try:
            resp = requests.get(url, timeout=self.config.REQUEST_TIMEOUT)
            resp.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ApiRequestError(f"ExchangeRate-API request failed: {e}")

        if resp.status_code == 401:
            raise ApiRequestError("ExchangeRate-API: Unauthorized (401)")
        elif resp.status_code == 429:
            raise ApiRequestError("ExchangeRate-API: Too Many Requests (429)")
        elif resp.status_code >= 400:
            raise ApiRequestError(f"ExchangeRate-API: HTTP {resp.status_code}")

        try:
            data = resp.json()
        except ValueError:
            raise ApiRequestError("ExchangeRate-API: invalid JSON response")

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
