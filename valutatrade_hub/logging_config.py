import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging(log_path: str) -> None:
    """
    Настройка логирования приложения в файл с ротацией.

    Логи сохраняются в UTF-8 формате, с ротацией по 1 МБ и 3 резервными копиями.

    Args:
        log_path (str): Путь к файлу лога.
        Если каталог не существует, создается автоматически.
    """
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)

    handler = RotatingFileHandler(
        log_path,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )

    formatter = logging.Formatter(
        "INFO %(asctime)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)
