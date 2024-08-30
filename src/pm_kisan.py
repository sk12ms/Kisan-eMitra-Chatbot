import warnings

import src.constants as constants_utils
import src.vector_store as vector_store_utils
from src.logger_utils import logger

logger = logger.getLogger(__name__)

warnings.filterwarnings("ignore")


class PM_KISAN:
    def __init__(self):
        self.vector_utils_obj = (
            vector_store_utils.VECTOR_STORE_UTILS()
        )  # Instantiate vector_utils class object

        self.load_create_index()

    def load_create_index(self):
        """
        Loads the existing vector store or create the new vector store if indices are not present
        """
        try:
            self.vector_utils_obj.load_create_index()
        except Exception as e:
            logger.exception(f"Encountered exception {e}")

    def get_greeting_message(self):
        return constants_utils.GREETING_MESSAGE

    def get_most_frequent_queries(self):
        """
        Get the most frequently asked queries
        """
        queries = constants_utils.MOST_FREQUENT_QUERIES
        return [query[0] for query in queries]

    def get_faqs(self):
        """
        Get the frequently asked queries
        """
        faqs = constants_utils.FAQs
        return [faq[0] for faq in faqs]

    def response_feedback(self, message):
        logger.info(message)

    def submit_bot_query(self, query, history):
        """
        Submit user query to the chatbot and maintain the history
        """
        logger.info(f"Query: {query}")
        history = history + [[query, ""]]
        return ["", history]

    def get_response_from_vector_store(self, query, scheme_name):
        """
        Get response from the vector store based on the similarity search
        """
        # Find similar queries from vector store for the user given query
        similar_query, similarity_score = self.vector_utils_obj.query(
            query, scheme_name
        )
        logger.info(
            f"Similar query retrieved from vector store: {similar_query} with Score: {similarity_score}"
        )

        # Check similarity score threshold
        if similarity_score >= constants_utils.SIMILARITY_SCORE_THRESHOLD:
            # Extract response and query intent
            response, query_intent = (
                similar_query.metadata["response"],
                similar_query.metadata["query_intent"],
            )
            # Append greeting prefix
            # if query_intent not in ["convo_starter"]:
            #     response = f"Dear Beneficiary, {response}"
        else:  # Default response
            response, query_intent = constants_utils.DEFAULT_RESPONSE, "Invalid"

        return query_intent, response

    def get_response_from_convo_vector_store(self, query):
        # Find similar queries from vector store for the user given query
        similar_query, similarity_score = self.vector_utils_obj.query_conversation(
            query
        )
        logger.info(
            f"Similar query retrieved from vector store: {similar_query} with Score: {similarity_score}"
        )

        # Check similarity score threshold
        if similarity_score >= constants_utils.SIMILARITY_SCORE_THRESHOLD:
            # Extract response and query intent
            response, query_intent = (
                similar_query.metadata["response"],
                similar_query.metadata["query_intent"],
            )
        else:  # Default response
            response, query_intent = constants_utils.DEFAULT_RESPONSE, "Invalid"

        return query_intent, response
