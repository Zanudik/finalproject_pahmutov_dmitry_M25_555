import logging
from typing import List

from .api_clients import BaseApiClient
from .storage import RatesStorage

logger = logging.getLogger(__name__)


class RatesUpdater:
    def __init__(self, clients: List[BaseApiClient], storage: RatesStorage):
        self.clients = clients
        self.storage = storage

    def run_update(self):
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
