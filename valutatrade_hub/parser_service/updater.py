import logging
from typing import List

from .api_clients import BaseApiClient
from .storage import RatesStorage

logger = logging.getLogger(__name__)


class RatesUpdater:
    """
    Класс для обновления курсов валют с нескольких API-клиентов.

    Объединяет результаты всех клиентов и сохраняет их через RatesStorage.
    Поддерживает отказоустойчивость: падение одного клиента не останавливает процесс.

    Attributes:
        clients (List[BaseApiClient]): Список API-клиентов для получения курсов.
        storage (RatesStorage): Объект для сохранения и загрузки курсов.
    """

    def __init__(self, clients: List[BaseApiClient], storage: RatesStorage):
        """
        Инициализация RatesUpdater.

        Args:
            clients (List[BaseApiClient]): API-клиенты для обновления курсов.
            storage (RatesStorage): Объект хранения курсов валют.
        """
        self.clients = clients
        self.storage = storage

    def run_update(self):
        """
        Выполняет обновление курсов валют.

        Шаги:
            1. Опрашивает все клиенты (clients) по очереди.
            2. Объединяет полученные курсы в один словарь.
            3. Логирует успешные и неуспешные обновления для каждого клиента.
            4. Сохраняет все полученные курсы через RatesStorage:
                - обновляет snapshot в rates.json
                - добавляет новые записи в историю exchange_rates.json
            5. Если ни один клиент не вернул данные, выводится предупреждение.

        Логи:
            - INFO: начало обновления, успешные обновления, количество обновленных курсов
            - ERROR: неудачные запросы к конкретному клиенту
            - WARNING: отсутствие новых данных для обновления
        """
        all_rates = {}
        logger.info("Starting rates update...")
        for client in self.clients:
            source_name = client.__class__.__name__
            logger.info(f"Fetching from {source_name}...")
            try:
                rates = client.fetch_rates()
                all_rates.update(rates)
                logger.info(f"OK ({len(rates)} rates)")
            except Exception as e:
                logger.error(f"Failed to fetch from {source_name}: {e}")

        if all_rates:
            self.storage.save_rates(all_rates)
            logger.info(f"Update successful. Total rates updated: {len(all_rates)}")
        else:
            logger.warning("No rates fetched. Update skipped.")
