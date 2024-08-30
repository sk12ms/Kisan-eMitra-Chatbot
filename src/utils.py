import time
from functools import wraps

from src.logger_utils import logger

logger = logger.getLogger(__name__)


def timing(func):
    """
    This decorator prints the execution time for the decorated function.
    Usage:
        @timing
        def function(self):
            .....
            .....
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        logger.info("{} took: {} seconds".format(func.__name__, round(end - start, 2)))
        return result

    return wrapper
