import os
import json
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
        # Instantiate FARMER_PROFILE class object
        self.farmer_profile_obj = farmer_profile_utils.FARMER_PROFILE()
        # Instantiate langchain_utils class object
        self.langchain_utils_obj = langchain_utils.LANGCHAIN_UTILS()
        # Instantiate translator_utils class object
        self.translator_utils_obj = translator_utils.TRANSLATOR()
        # Instantiate vector_utils class object
        self.vector_utils_obj = vector_store_utils.VECTOR_STORE_UTILS()

        self.user_id = user_id
        # Load farmer profile from DB
        self.load_farmer_profile()
        # Get farmer profile of the given user_id
        self.get_farmer_profile(source="db", format="dict")

        # Load index from the vector store
        if constants_utils.RESPONSE_GENERATION_METHOD == "vector_store":
            self.load_create_index()
        
        # Create the dictionary for caching the INDIC language translation for most frequent queries and FAQs
        # self.translate_most_frequent_queries_faqs_to_indic_language()
        
    
    def translate_most_frequent_queries_faqs_to_indic_language(self):
        self.mfaqs_indic = {
            constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE: constants_utils.MOST_FREQUENT_QUERIES[:]
        }
        self.faqs_indic = {
            constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE: constants_utils.FAQs[:]
        }

        # Translate the most frequent queries and FAQs at the loading of the app (do this only once as most frequent queries and FAQs doesn't change at the runtime.)
        for language in list(constants_utils.INDIC_LANGUAGES.keys()):
            if language == constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE:
                continue
            # Get most frequent queries into the selected language
            self.mfaqs_indic[language] = self.get_most_frequent_queries(language=language)
            # Get FAQs into the selected language
            self.faqs_indic[language] = self.get_faqs(language=language)

    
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
                user_id=self.user_id, format=format)
        elif source == "dummy":
            self.farmer_profile = self.farmer_profile_obj.get_dummy_farmer_profile(
                format=format, user_id=self.user_id)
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
                source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE, target_language=language
            ) if language != "English" else query[0]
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
                source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE, target_language=language
            ) if language != "English" else faq[0]
            for faq in faqs
        ]
    

    def upvote_response(self):
        logger.info(f"Upvote answer")
        return [""]
    

    def downvote_response(self):
        logger.info(f"Downvote answer")
        return [""]
    

    def harmful_unethical_response(self):
        logger.info(f"Harmful or Unethical answer")
        return [""]


    def submit_bot_query(self, query, history, language):
        """
            Submit user query to the chatbot and maintain the history
        """
        logger.info(f"Query: {query}")
        # Translate non-English query to English to be processed by the LLM
        if language != "English":
            query = self.get_indic_google_translate(text=query, source_language=language, target_language=language)
            logger.info(f"Query translated to {language} is: {query}")
        history = history + [[query, ""]]
        return ["", history]


    def post_process_response(self, response):
        logger.info(f"Post-processing the response...")
        
        # Replace template tags with the actual farmer details extracted from DB
        response = response.replace("<<Beneficiary Name>>", self.farmer_profile["Farmer_Name"])
        response = response.replace("<<Name of Officer>>", self.farmer_profile["OfficerName"])
        response = response.replace("<<Phone Number>>", str(self.farmer_profile["OfficerMobileNumber"]))
        response = response.replace("<<Office Address>>", self.farmer_profile["OfficerAddress"])
        response = response.replace("<<Ineligibility Date>>", self.farmer_profile["Date_Of_Ineligibility"])
        response = response.replace("<<Ineligibility Reason>>", self.farmer_profile.get("ineligibility_reason", "you don't own any land"))
        response = response.replace("<<Date of Death>>", self.farmer_profile["Date_of_Death"])
        response = response.replace("<<Missing Mandatory Requirements>>", self.farmer_profile.get("missing_requirements_reason", "bank details are missing"))
        response = response.replace("<<Account Number>>", self.farmer_profile["Bank_Account_Number"])
        response = response.replace("<<Bank Name>>", self.farmer_profile["BankName"])
        response = response.replace("<<Last Installment Credit Date>>", self.farmer_profile["Bank_CreditDate"])
        
        response = response.strip()
        return response
    

    def detect_query_intent(self, query, user_id, language, scheme_name="PM Kisan", response_generation_method=constants_utils.RESPONSE_GENERATION_METHOD):
        """
            Detect intent of the query
        """
        # Create the day-wise logs file
        today = datetime.now().strftime("%Y-%m-%d")
        api_log_filename = os.path.join(
            constants_utils.LOGGING_DATA_PATH, f"detect_query_intent_{today}.json")

        # Using Vector store method
        if response_generation_method == "vector_store":
            similar_query, _ = self.vector_utils_obj.query(query, scheme_name)
            query_intent = similar_query.metadata["query_intent"]
        
        # Using Zero-shot classification model classifier
        elif response_generation_method == "intent_detection":
            query_intent = self.langchain_utils_obj.detect_query_intent(query)
        
        # Prepare the JSON line for logging query and it's intent
        query_intent_json = {
            "user_id": user_id,
            "query": query,
            "query_intent": query_intent,
            "language": language,
            "scheme_name": scheme_name,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%s")
        }
        with open(api_log_filename, 'a') as outfile:
            json.dump(query_intent_json, outfile)
            outfile.write("\n")
        
        logger.info(f"query_intent: {query_intent}")
        return query_intent_json


    def get_response_from_vector_store(self, query, scheme_name):
        """
            Get response from the vector store based on the similarity search
        """
        # Find similar queries from vector store for the user given query
        similar_query, similarity_score = self.vector_utils_obj.query(query, scheme_name)
        logger.info(f"Similar query retrieved from vector store: {similar_query} with Score: {similarity_score}")
        
        # Check similarity score threshold
        if similarity_score >= constants_utils.SIMILARITY_SCORE_THRESHOLD:
            # Extract response
            response = similar_query.metadata["response"]
            # Extract query intent
            query_intent = similar_query.metadata["query_intent"]
            # Append greeting prefix
            # if query_intent not in ["convo_starter"]:
            #     response = f"Dear Beneficiary, {response}"
        
        # Handle query to ask follow up questions
        else:
            # Default response
            response, query_intent = constants_utils.DEFAULT_RESPONSE["response"], constants_utils.DEFAULT_RESPONSE["query_intent"]
        
        return query_intent, response


    def get_bot_response(self, user_id, session_id, scheme_name, history, language):
        """
            Get response from the chatbot for the user asked query in the selected language
        """
        # Create the day-wise logs file
        today = datetime.now().strftime("%Y-%m-%d")
        api_log_filename = os.path.join(
            constants_utils.LOGGING_DATA_PATH, f"get_bot_response_{today}.json")
        
        query = history[-1][0]
        logger.info(f"Query: {query} for Scheme Name: {scheme_name}")
        
        if not query or len(query.strip()) == 0:
            logger.warning(f"Empty query!")
            response = constants_utils.ERROR_CODES["EMPTY_QUERY_ERROR"][1]
        else:
            # Translate non-English query to English to be processed by the LLM
            if language != "English":
                query = self.get_indic_google_translate(text=query, source_language=language, target_language="English")
                logger.info(f"Query translated to English is: {query}")
            
            # Detect query intent and get the response
            if constants_utils.RESPONSE_GENERATION_METHOD == "vector_store":
                # Find similar query
                query_intent, response = self.get_response_from_vector_store(query=query, scheme_name=scheme_name)

            elif constants_utils.RESPONSE_GENERATION_METHOD == "intent_detection":
                # Detect intent of the query
                query_intent = self.detect_query_intent(query=query, user_id=user_id, language=language, scheme_name=scheme_name)
                # Get chatbot response
                response = self.langchain_utils_obj.get_bot_response(query_intent, self.farmer_profile)
            
            # Post process the answer
            response = self.post_process_response(response)
        
        # Prepare the JSON line for logging query, it's intent, and response
        query_intent_response_json = {
            "user_id": user_id,
            "session_id": session_id,
            "query": query,
            "query_intent": query_intent,
            "language": language,
            "response": response,
            "scheme_name": scheme_name,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%s")
        }
        with open(api_log_filename, 'a') as outfile:
            json.dump(query_intent_response_json, outfile)
            outfile.write("\n")
        
        # Translate English response to the Indic language
        if language != "English":
            query_intent_response_json["response"] = self.get_indic_google_translate(text=response, source_language="English", target_language=language)
        
        logger.info(f"Response: {query_intent_response_json['response']}")
        return query_intent_response_json


    def get_asr_output(self, audio_file="x.mp3", language="English"):
        """
            Convert audio recorded user query transcribed into the text format
        """
        return self.translator_utils_obj.get_asr_output(audio_file, language)

    
    def text_to_speech(self, audio_file="x.mp3", response="", language="English", backend=False):
        """
            Convert final text response into the speech format in the user selected language
        """
        # 1st None in below return is to clear out the Recorded Audio from farmer
        return self.translator_utils_obj.text_to_speech(audio_file, response, language, backend)


    def clear_history(self, language):
        """
            Clear current session chat history and display the greeting message in the user selected language
        """
        greeting_message = self.post_process_response(response=constants_utils.GREETING_MESSAGE)
        greeting_message = self.get_indic_google_translate(
            text=greeting_message,
            source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
            target_language=language
        )
        # Post process the answer
        # return self.langchain_utils_obj.post_process_response(response, farmer_profile)
        return ["", [("", greeting_message),]]
    

    def clear_audios(self):
        return [None]*2
    

    def get_indic_google_translate(self, text, source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE, target_language="Hindi"):
        """
            Translates the text from source_language into the target_language
        """
        return self.translator_utils_obj.get_indic_google_translate(
            text, source_language, target_language
        )
    

    def click_handler_for_language_selection(self, history, language):
        """
            Translate current session chat history into the user selected language
        """
        logger.info(f"Selected language: {language}")
        translated_history = []
        for hist in history:
            query = ""
            response = ""
            if hist[0]:
                query = self.get_indic_google_translate(hist[0], source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE, target_language=language)
            if hist[1]:
                response = self.get_indic_google_translate(hist[1], source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE, target_language=language)
            translated_history.append([query, response])
        return translated_history
