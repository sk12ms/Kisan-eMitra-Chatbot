import warnings
import time
import random
import src.constants as constants_utils
import src.farmer_profile as farmer_profile_utils
import src.langchain_utils as langchain_utils
import src.translator as translator_utils
import src.vector_store as vector_store_utils
from src.logger_utils import logger
logger = logger.getLogger(__name__)

warnings.filterwarnings("ignore")


class PM_KISAN:
    def __init__(self):
        # Instantiate FARMER_PROFILE class object
        self.farmer_profile_obj = farmer_profile_utils.FARMER_PROFILE()
        # Instantiate langchain_utils class object
        self.langchain_utils_obj = langchain_utils.LANGCHAIN_UTILS()
        # Instantiate translator_utils class object
        self.translator_utils_obj = translator_utils.TRANSLATOR()
        # Instantiate vector_utils class object
        self.vector_utils_obj = vector_store_utils.VECTOR_STORE_UTILS()

        # Load farmer profile from DB
        self.load_farmer_profile()

        # Load index from the vector store
        if constants_utils.RESPONSE_GENERATION_METHOD == "vector_store":
            self.load_create_index()

    
    # Initialize index (vector store)
    def load_create_index(self):
        """
            Loads the existing vector store or create the new vector store if indices are not present
        """
        try:
            self.vector_utils_obj.load_create_index()
        except Exception as e:
            logger.exception(f"Encountered exception {e}")

    
    def get_farmer_profile(self, farmer_sr_no, source="db", format="dict"):
        """
            Get the farmer's profile of the given farmer_sr_no
        """
        if source == "db":
            return self.farmer_profile_obj.get_farmer_profile_from_db(farmer_sr_no=farmer_sr_no, format=format)
        elif source == "dummy":
            return self.farmer_profile_obj.get_dummy_farmer_profile(format=format, farmer_sr_no=farmer_sr_no)
        else:
            # By default return as the FARMER_PROFILE object
            return self.farmer_profile_obj
        
    
    def load_farmer_profile(self):
        return self.farmer_profile_obj.load_farmer_profile()

    
    def get_greeting_message(self):
        return constants_utils.GREETING_MESSAGE
    

    # Interface to Upvote the answer
    def upvote_response(self):
        logger.info(f"Upvote answer")
        return [""]
    

    # Interface to Downvote the answer
    def downvote_response(self):
        logger.info(f"Downvote answer")
        return [""]
    

    # Interface to submit Harmful and Unethical answer
    def harmful_unethical_response(self):
        logger.info(f"Harmful or Unethical answer")
        return [""]


    # Interface to submit the query to chatbot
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
    

    def detect_query_intent(self, query, response_generation_method=constants_utils.RESPONSE_GENERATION_METHOD):
        """
            Detect intent of the query
        """
        if response_generation_method == "intent_detection":
            return self.langchain_utils_obj.detect_query_intent(query)
        
        elif response_generation_method == "vector_store":
            similar_query = self.vector_utils_obj.query(query)
            query_intent = similar_query[0][0].metadata["query_intent"]
            logger.info(f"query_intent: {query_intent}")
            return query_intent
    

    def get_response_from_vector_store(self, query, farmer_profile):
        """
            Get response from the vector store based on the similarity search
        """
        # Find similar queries from vector store for the user given query
        similar_query = self.vector_utils_obj.query(query)
        logger.info(f"Similar query retrieved from vector store: {similar_query}")
        
        # Check similarity score threshold
        similarity_score = similar_query[0][1]
        if similarity_score >= constants_utils.SIMILARITY_SCORE_THRESHOLD:
            # Extract response
            response = similar_query[0][0].metadata["response"]
        
        # Handle query to ask follow up questions
        else:
            # import pdb; pdb.set_trace()
            # Default response
            response = "Dear <<Beneficiary Name>>, I could not able to understand your query. Please provide me more details about your query. \nYou can click on the most frequently asked queries or scheme information, guidelines & commonly asked questions shown below."
        
        # Post process the answer
        return self.langchain_utils_obj.post_process_response(response, farmer_profile)


    # Interface to get the response from the chatbot
    def get_bot_response(self, history, language, farmer_sr_no):
        """
            Get response from the chatbot for the user asked query in the selected language
        """
        query = history[-1][0]
        logger.info(f"Query: {query}")
        
        if not query or len(query.strip()) == 0:
            logger.warning(f"Empty query!")
            response = constants_utils.ERROR_CODES["EMPTY_QUERY_ERROR"][1]
        else:
            # Get farmer profile
            farmer_profile = self.get_farmer_profile(
                farmer_sr_no=farmer_sr_no,
                source="db",
                format="dict"
            )
            logger.info(f"Total attributes in farmer_profile: {len(farmer_profile)}")
            
            # Translate non-English query to English to be processed by the LLM
            if language != "English":
                query = self.get_indic_google_translate(text=query, source_language=language, target_language="English")
                logger.info(f"Query translated to English is: {query}")
            
            if constants_utils.RESPONSE_GENERATION_METHOD == "vector_store":
                # NOTE: Adding artificial time sleep bcoz the vector store method is super-fast in generating the response. This would give feel that the AI model is working super-fast. Which may not seems intuitive.
                time.sleep(random.uniform(0.5, 2))
                # Find similar query
                response = self.get_response_from_vector_store(query, farmer_profile)

            elif constants_utils.RESPONSE_GENERATION_METHOD == "intent_detection":
                # Detect intent of the query
                query_intent = self.detect_query_intent(query)
                # Get chatbot response
                response = self.langchain_utils_obj.get_bot_response(query_intent, farmer_profile)
        
        # Translate English response to the Indic language
        if language != "English":
            response = self.get_indic_google_translate(text=response, source_language="English", target_language=language)
        
        logger.info(f"Response: {response}")
        return response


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


    # Interface to clear the chatbot history
    def clear_history(self, language):
        """
            Clear current session chat history and display the greeting message in the user selected language
        """
        greeting_message = self.get_indic_google_translate(
            text=constants_utils.GREETING_MESSAGE,
            source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
            target_language=language
        )
        return ["", [("", greeting_message),]]
    

    def clear_audios(self):
        return [None]*2
    

    # Interface to get the Indic language translation of the given input query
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
