import logging
from functools import wraps


def log_action(action: str, verbose: bool = False):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(__name__)
            try:
                result = func(*args, **kwargs)
                logger.info(
                    f"{action} result=OK args={args} kwargs={kwargs}"
                )
                return result
            except Exception as exc:
                logger.info(
                    f"{action} result=ERROR error_type={type(exc).__name__} "
                    f"error_message='{exc}'"
                )
                raise
        return wrapper
    return decorator
