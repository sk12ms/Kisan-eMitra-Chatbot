import logging
import random
import warnings

import gradio as gr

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


# Enable/Disable gradio buttons
enable_btn = gr.Button.update(interactive=True)
disable_btn = gr.Button.update(interactive=False)


class PM_KISAN:
    def __init__(self):
        # Instantiate FARMER_PROFILE class object
        self.farmer_profile_obj = farmer_profile_utils.FARMER_PROFILE()
        # Instantiate langchain_utils class object
        self.langchain_utils_obj = langchain_utils.LANGCHAIN_UTILS()
        # Instantiate translator_utils class object
        self.translator_utils_obj = translator_utils.TRANSLATOR()

        # Load farmer profile from DB
        self.load_farmer_profile()

    
    def get_farmer_profile(self, farmer_sr_no, source="db", format="dict"):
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
        return [(None, constants_utils.GREETING_MESSAGE),]
    

    # Interface to Upvote the answer
    def upvote_response(self):
        logger.info(f"Upvote answer")
        return [""] + [disable_btn,] * 3
    

    # Interface to Downvote the answer
    def downvote_response(self):
        logger.info(f"Downvote answer")
        return [""] + [disable_btn,] * 3
    

    # Interface to submit Harmful and Unethical answer
    def harmful_unethical_response(self):
        logger.info(f"Harmful or Unethical answer")
        return [""] + [disable_btn,] * 3


    # Interface to submit the query to chatbot
    def submit_bot_query(self, query, history):
        history = self.langchain_utils_obj.submit_bot_query(query, history)
        return ("", history) + (disable_btn,) * 3
    

    # Interface to get the response from the chatbot
    def get_bot_response(self, history, language, farmer_sr_no):
        # Get farmer profile
        farmer_profile = self.get_farmer_profile(
            farmer_sr_no=farmer_sr_no,
            source="db",
            format="dict"
        )
        logger.info(f"Total attributes in farmer_profile: {len(farmer_profile)}")

        # Translate Indic language query input to English for LLM and down-the-line tasks processing
        query = history[-1][0]
        logger.info(f"Query: {query}")
        
        # Translate non-English query to English to be processed by the LLM
        if language != "English":
            query = self.translator_utils_obj.get_indic_google_translate(text=query, language="English")
            logger.info(f"Query coverted to English is: {query}")
        
        # Get chatbot response
        response, history = self.langchain_utils_obj.get_bot_response(history, query, farmer_profile)
        
        # Translate English response to the Indic language
        if language != "English":
            response = self.translator_utils_obj.get_indic_google_translate(text=response, language=language)
            logger.info(f"Response coverted to {language} is: {response}")
        
        return response, history, enable_btn


    def get_asr_output(self, audio_file="x.mp3", language="English"):
        return self.translator_utils_obj.get_asr_output(audio_file, language)

    
    def text_to_speech(self, audio_file="x.mp3", history=[], language="English"):
        return [self.translator_utils_obj.text_to_speech(audio_file, history, language)] + [enable_btn,] * 4


    # Interface to clear the chatbot history
    def clear_history(self, language):
        greeting_message = self.translator_utils_obj.get_indic_google_translate(constants_utils.GREETING_MESSAGE, language)
        return ("", [("", greeting_message),]) + (disable_btn,)*4
    

    def clear_audios(self):
        return [None]*2
    

    # Interface to get the Indic language translation of the given input query
    def get_indic_google_translate(self, eng_ans, language="Hindi"):
        return self.translator_utils_obj.get_indic_google_translate(
            eng_ans, language
        )
