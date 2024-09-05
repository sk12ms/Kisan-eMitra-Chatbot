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


def remove_pii(input_string):
    digit_count = sum(c.isdigit() for c in input_string)
    if digit_count >= 9:  # Beneficiary ID has 9 digits and other
        result = "".join(["X" if c.isdigit() else c for c in input_string])
        return result.strip()
    return input_string.strip()
