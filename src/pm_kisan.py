import logging
import warnings

import src.constants as constants_utils
import src.langchain_utils as langchain_utils
import src.translator as translator_utils

logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


warnings.filterwarnings("ignore")


class PM_KISAN:
    def __init__(self):
        # Instantiate langchain_utils class object
        self.langchain_utils_obj = langchain_utils.LANGCHAIN_UTILS()
        # Instantiate translator_utils class object
        self.translator_utils_obj = translator_utils.TRANSLATOR()


    # Define query on index to retrieve the most relevant top K documents from the vector store
    def query(self, question, question_category):
        """
        Args:
            mode: can be any of [default, embedding]
            response_mode: can be any of [default, compact, tree_summarize]
        """
        logger.info("Querying...")

        return self.langchain_utils_obj.query(
            question=question, question_category=question_category
        )