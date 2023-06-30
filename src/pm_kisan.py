import logging
import warnings

import src.constants as constants_utils
import src.farmer_profile as farmer_profile_utils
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
        # Instantiate FARMER_PROFILE class object
        self.farmer_profile_obj = farmer_profile_utils.FARMER_PROFILE()
        # Instantiate langchain_utils class object
        self.langchain_utils_obj = langchain_utils.LANGCHAIN_UTILS()
        # Instantiate translator_utils class object
        self.translator_utils_obj = translator_utils.TRANSLATOR()

    
    def get_farmer_profile(self, format="dict"):
        if format == "dict":
            return self.farmer_profile_obj.__dict__
        else:
            return self.farmer_profile_obj
            


    def get_greeting_message(self):
        return [(None, constants_utils.GREETING_MESSAGE),]
    

    # Interface to Upvote the answer
    def get_upvote_last_response(self):
        return None
    

    # Interface to Downvote the answer
    def get_downvote_last_response(self):
        return None
    

    # Interface to Regenerate the answer
    def get_regenerate_http_bot(self):
        return None
    

    # Interface to set the query input language
    def set_query_input_language(self, language):
        self.langchain_utils_obj.query_input_language = language
        logger.info(f"Language: {self.langchain_utils_obj.language}")
    

    # Interface to submit the query to chatbot
    def submit_bot_query(self, query, history):
        return self.langchain_utils_obj.submit_bot_query(query, history)
    

    # Interface to get the response from the chatbot
    def get_bot_response(self, history):
        self.get_farmer_profile()
        return self.langchain_utils_obj.get_bot_response(history)


    # Interface to clear the chatbot history
    def clear_history(self):
        return self.langchain_utils_obj.clear_history()    
    

    # Interface to get the Indic language translation of the given input query
    def get_indic_google_translate(self, eng_ans, language="Hindi"):
        return self.translator_utils_obj.get_indic_google_translate(
            eng_ans, language
        )
