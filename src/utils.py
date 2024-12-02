import time
from functools import wraps
from itertools import chain, combinations

import src.constants as constants_utils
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


def responses_list(vector_utils_obj):
    docs = vector_utils_obj.load_documents(
        doc_filepath=constants_utils.VALID_RESPONSES_DATA_PATH, filter_on_scheme=False
    )
    docs.extend(
        vector_utils_obj.load_documents(
            doc_filepath=constants_utils.CONVERSATIONAL_RESPONSES_DATA_PATH,
            filter_on_scheme=False,
        )
    )
    all_responses = set([doc.metadata["response"] for doc in docs])
    all_responses.add(constants_utils.DEFAULT_RESPONSE)

    schemes = constants_utils.VALID_SCHEME_NAMES
    # Wrong Scheme Selection
    for scheme_one in schemes:
        for scheme_two in schemes:
            if scheme_one != scheme_two:
                all_responses.add(
                    constants_utils.WRONG_SCHEME_RESPONSE.format(
                        found_scheme_name=scheme_one, scheme_name=scheme_two
                    )
                )

    # Multiple Scheme Query
    powerset = list(
        chain.from_iterable(
            combinations(schemes, r) for r in range(1, len(schemes) + 1)
        )
    )
    for options in powerset:
        all_responses.add(
            constants_utils.MULTIPLE_SCHEME_RESPONSE.format(
                found_scheme_name=", ".join(sorted(options)),
            )
        )
    return all_responses
