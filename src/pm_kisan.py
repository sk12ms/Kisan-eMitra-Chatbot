import json
import os
import warnings
from datetime import datetime

import src.constants as constants_utils
import src.farmer_profile as farmer_profile_utils
import src.langchain_utils as langchain_utils
import src.translator as translator_utils
import src.vector_store as vector_store_utils
from src.logger_utils import logger

logger = logger.getLogger(__name__)

warnings.filterwarnings("ignore")


class PM_KISAN:
    def __init__(self, user_id=constants_utils.USER_ID):
        self.farmer_profile_obj = (
            farmer_profile_utils.FARMER_PROFILE()
        )  # Instantiate FARMER_PROFILE class object
        self.langchain_utils_obj = (
            langchain_utils.LANGCHAIN_UTILS()
        )  # Instantiate langchain_utils class object
        self.translator_utils_obj = (
            translator_utils.TRANSLATOR()
        )  # Instantiate translator_utils class object
        self.vector_utils_obj = (
            vector_store_utils.VECTOR_STORE_UTILS()
        )  # Instantiate vector_utils class object

        self.user_id = user_id
        self.load_farmer_profile()  # Load farmer profile from DB
        self.get_farmer_profile(
            source="db", format="dict"
        )  # Get farmer profile of the given user_id

        if (
            constants_utils.RESPONSE_GENERATION_METHOD == "vector_store"
        ):  # Load index from the vector store
            self.load_create_index()

    def load_create_index(self):
        """
        Loads the existing vector store or create the new vector store if indices are not present
        """
        try:
            self.vector_utils_obj.load_create_index()
        except Exception as e:
            logger.exception(f"Encountered exception {e}")

    def get_farmer_profile(self, source="db", format="dict"):
        """
        Get the farmer's profile
        """
        if source == "db":
            self.farmer_profile = self.farmer_profile_obj.get_farmer_profile_from_db(
                user_id=self.user_id, format=format
            )
        elif source == "dummy":
            self.farmer_profile = self.farmer_profile_obj.get_dummy_farmer_profile(
                format=format, user_id=self.user_id
            )
        else:
            # By default return as the FARMER_PROFILE object
            self.farmer_profile = self.farmer_profile_obj.__dict__

        logger.info(f"Total attributes in farmer_profile: {len(self.farmer_profile)}")

    def load_farmer_profile(self):
        return self.farmer_profile_obj.load_farmer_profile()

    def get_greeting_message(self):
        return self.post_process_response(response=constants_utils.GREETING_MESSAGE)

    def get_most_frequent_queries(self, language="English"):
        """
        Get the most frequently asked queries in the given language
        """
        queries = constants_utils.MOST_FREQUENT_QUERIES
        return [
            self.get_indic_google_translate(
                text=query[0],
                source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
                target_language=language,
            )
            if language != "English"
            else query[0]
            for query in queries
        ]

    def get_faqs(self, language="English"):
        """
        Get the frequently asked queries in the given language
        """
        faqs = constants_utils.FAQs
        return [
            self.get_indic_google_translate(
                text=faq[0],
                source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
                target_language=language,
            )
            if language != "English"
            else faq[0]
            for faq in faqs
        ]

    def response_feedback(self, message):
        logger.info(message)

    def submit_bot_query(self, query, history, language):
        """
        Submit user query to the chatbot and maintain the history
        """
        logger.info(f"Query: {query}")
        # Translate non-English query to English to be processed by the LLM
        if language != "English":
            query = self.get_indic_google_translate(
                text=query, source_language=language, target_language=language
            )
            logger.info(f"Query translated to {language} is: {query}")
        history = history + [[query, ""]]
        return ["", history]

    def post_process_response(self, response):
        logger.info("Post-processing the response...")

        # Replace template tags with the actual farmer details extracted from DB
        response = response.replace(
            "<<Beneficiary Name>>", self.farmer_profile["Farmer_Name"]
        )
        response = response.replace(
            "<<Name of Officer>>", self.farmer_profile["OfficerName"]
        )
        response = response.replace(
            "<<Phone Number>>", str(self.farmer_profile["OfficerMobileNumber"])
        )
        response = response.replace(
            "<<Office Address>>", self.farmer_profile["OfficerAddress"]
        )
        response = response.replace(
            "<<Ineligibility Date>>", self.farmer_profile["Date_Of_Ineligibility"]
        )
        response = response.replace(
            "<<Ineligibility Reason>>",
            self.farmer_profile.get("ineligibility_reason", "you don't own any land"),
        )
        response = response.replace(
            "<<Date of Death>>", self.farmer_profile["Date_of_Death"]
        )
        response = response.replace(
            "<<Missing Mandatory Requirements>>",
            self.farmer_profile.get(
                "missing_requirements_reason", "bank details are missing"
            ),
        )
        response = response.replace(
            "<<Account Number>>", self.farmer_profile["Bank_Account_Number"]
        )
        response = response.replace("<<Bank Name>>", self.farmer_profile["BankName"])
        response = response.replace(
            "<<Last Installment Credit Date>>", self.farmer_profile["Bank_CreditDate"]
        )

        response = response.strip()
        return response

    def detect_query_intent(self, query, user_id, language):
        """
        Detect intent of the query
        """
        # Create the day-wise logs file
        today = datetime.now().strftime("%Y-%m-%d")
        api_log_filename = os.path.join(
            constants_utils.LOGGING_DATA_PATH, f"detect_query_intent_{today}.json"
        )

        # Using Zero-shot classification model classifier
        query_intent = self.langchain_utils_obj.detect_query_intent(query)

        # Prepare the JSON line for logging query and it's intent
        query_intent_json = {
            "user_id": user_id,
            "query": query,
            "query_intent": query_intent,
            "language": language,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%s"),
        }
        with open(api_log_filename, "a") as outfile:
            json.dump(query_intent_json, outfile)
            outfile.write("\n")

        logger.info(f"query_intent: {query_intent}")
        return query_intent_json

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

    def get_bot_response(self, query, user_id, session_id, scheme_name, language):
        """
        Get response from the chatbot for the user asked query in the selected language
        """
        # Create the day-wise logs file
        time_start = datetime.now()
        today = time_start.strftime("%Y-%m-%d")
        api_log_filename = os.path.join(
            constants_utils.LOGGING_DATA_PATH, f"get_bot_response_{today}.json"
        )

        logger.info(f"Query: {query} for Scheme Name: {scheme_name}")

        if not query or len(query.strip()) == 0:
            logger.warning("Empty query!")
            response = constants_utils.ERROR_CODES["EMPTY_QUERY_ERROR"][1]
        else:
            # Translate non-English query to English to be processed by the LLM
            if language != "English":
                query = self.get_indic_google_translate(
                    text=query, source_language=language, target_language="English"
                )
                logger.info(f"Query translated to English is: {query}")

            # Detect query intent and get the response
            if constants_utils.RESPONSE_GENERATION_METHOD == "vector_store":
                # Find similar query
                query_intent, response = self.get_response_from_vector_store(
                    query=query, scheme_name=scheme_name
                )

            elif constants_utils.RESPONSE_GENERATION_METHOD == "intent_detection":
                # Detect intent of the query
                query_intent = self.detect_query_intent(
                    query=query, user_id=user_id, language=language
                )
                # Get chatbot response
                response = self.langchain_utils_obj.get_bot_response(
                    query_intent, self.farmer_profile
                )

            # Post process the answer
            response = self.post_process_response(response)

        # Prepare the JSON line for logging query, it's intent, and response
        response_time = (datetime.now() - time_start).total_seconds() * 1000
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

        # Translate English response to the Indic language
        if language != "English":
            query_intent_response_json["response"] = self.get_indic_google_translate(
                text=response, source_language="English", target_language=language
            )

        logger.info(f"Response: {query_intent_response_json['response']}")
        return query_intent_response_json

    def get_asr_output(self, audio_file="x.mp3", language="English"):
        """
        Convert audio recorded user query transcribed into the text format
        """
        return self.translator_utils_obj.get_asr_output(audio_file, language)

    def text_to_speech(
        self, audio_file="x.mp3", response="", language="English", backend=False
    ):
        """
        Convert final text response into the speech format in the user selected language
        """
        # 1st None in below return is to clear out the Recorded Audio from farmer
        return self.translator_utils_obj.text_to_speech(
            audio_file, response, language, backend
        )

    def get_indic_google_translate(
        self,
        text,
        source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
        target_language="Hindi",
    ):
        """
        Translates the text from source_language into the target_language
        """
        return self.translator_utils_obj.get_indic_google_translate(
            text, source_language, target_language
        )
