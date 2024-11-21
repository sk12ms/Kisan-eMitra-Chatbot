import json
import os
import warnings
from datetime import datetime

import src.constants as constants_utils
import src.vector_store as vector_store_utils
from src.logger_utils import logger
from src.router import ROUTER
from src.utils import remove_pii, responses_list, timing

logger = logger.getLogger(__name__)

warnings.filterwarnings("ignore")


class PM_KISAN:
    def __init__(self):
        self.vector_utils_obj = (
            vector_store_utils.VECTOR_STORE_UTILS()
        )  # Instantiate vector_utils class object
        self.router_obj = ROUTER(self.answer, self.invalid)
        self.all_responses = responses_list(self.vector_utils_obj)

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

    def answer(self, query, scheme_name="PM Kisan"):
        """
        Good for answering any query around government schemes, insurance, credit cards, etc. Scheme name(s) should be in the query. Do not use unless you have a question on schemes and ensure you frame it like a question. Return the output as it is.
        """
        if scheme_name == "General":
            scheme_name = "All Schemes"
        logger.info(f"Query: {query} for Scheme Name: {scheme_name}")

        query_intent, response = self.get_response_from_vector_store(
            query=query, scheme_name=scheme_name
        )
        return response + f"\nIntent: {query_intent}"

    def invalid(self, query):
        """
        Used to answer questions which are not about government schemes or questions which are invalid. Only use when you have a question that doesn't concern a government scheme in any way. Return the output as it is.
        """
        logger.info(f"Processing invalid query: {query}")
        query_intent, response = self.get_response_from_convo_vector_store(query)
        return response + f"\nIntent: {query_intent}"

    def get_agent_answer(self, query, session_id, scheme_name):
        agent = self.router_obj.get_agent(session_id, scheme_name)
        response = agent.chat(query)
        if "\nIntent: " in response.response:
            response, query_intent = response.response.split("\nIntent: ")
        else:
            response, query_intent = response.response, "Invalid"
        memory = self.router_obj.limit_router_history(agent)
        self.router_obj.update_memory(session_id, memory)
        return response, query_intent

    def get_deterministic_answer(self, query, scheme_name):
        response = self.answer(query, scheme_name)
        if "\nIntent: " in response:
            response, query_intent = response.split("\nIntent: ")
        else:
            response, query_intent = response, "Invalid"
        return response, query_intent

    @timing
    def get_bot_response(
        self, query, user_id, session_id, scheme_name, language="English"
    ):
        """
        Processes a user message with the router

        Parameters:
        query (str): User message to process
        session_id (str): Unique session id to keep track of agents

        Returns:
        str: The router response
        """
        time_start = datetime.now()
        query = remove_pii(query)
        logger.info(f"Processing query {query} for scheme name {scheme_name}.")
        try:
            if not query:
                raise Exception("Empty query received!")

            if constants_utils.USE_LLM:
                response, query_intent = self.get_agent_answer(
                    query, session_id, scheme_name
                )
            else:
                response, query_intent = self.get_deterministic_answer(
                    query, scheme_name
                )

            if response not in self.all_responses:
                logger.info("Valid response not found, default response is being sent.")
                response, query_intent = constants_utils.DEFAULT_RESPONSE, "Invalid"

        except Exception as e:
            logger.info(f"Encountered error {e}")
            response, query_intent = constants_utils.DEFAULT_RESPONSE, "Invalid"

        response_time = (datetime.now() - time_start).total_seconds() * 1000

        query_intent_response_json = self.log_response(
            user_id,
            session_id,
            query,
            query_intent,
            language,
            response,
            response_time,
            scheme_name,
        )

        logger.info(f"Response: {query_intent_response_json['response']}")
        return query_intent_response_json

    def clear_router_history(self, session_id):
        self.router_obj.clear_router_history(session_id)

    def log_response(
        self,
        user_id,
        session_id,
        query,
        query_intent,
        language,
        response,
        response_time,
        scheme_name,
    ):
        today = datetime.now().strftime("%Y-%m-%d")
        api_log_filename = os.path.join(
            constants_utils.LOGGING_DATA_PATH, f"get_bot_response_{today}.json"
        )

        # Prepare the JSON line for logging query, it's intent, and response
        query_intent_response_json = {
            "user_id": user_id,
            "session_id": session_id,
            "query": query,
            "query_intent": query_intent,
            "language": language,
            "response": response,
            "response_time": round(response_time),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%s"),
            "scheme_name": scheme_name,
        }
        with open(api_log_filename, "a") as outfile:
            json.dump(query_intent_response_json, outfile)
            outfile.write("\n")
        return query_intent_response_json
