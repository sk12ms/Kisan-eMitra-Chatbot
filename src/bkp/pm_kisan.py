import logging
import warnings

import gradio as gr
import time

import src.constants as constants_utils
import src.farmer_profile as farmer_profile_utils
import src.langchain_utils as langchain_utils
import src.translator as translator_utils
import src.query_response_template as query_response_template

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

        # Query input and response langauge
        self.query_input_language = "English"

    
    def get_farmer_profile(self, format="dict"):
        if format == "dict":
            return self.farmer_profile_obj.get_farmer_profile()
        else:
            return self.farmer_profile_obj
    

    def get_greeting_message(self):
        greeting_message = self.translator_utils_obj.get_indic_google_translate(constants_utils.GREETING_MESSAGE, self.query_input_language)
        return [(None, greeting_message),]
    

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
        self.query_input_language = language
        self.langchain_utils_obj.query_input_language = language
        logger.info(f"Language: {self.langchain_utils_obj.query_input_language}")
    

    # Interface to submit the query to chatbot
    def submit_bot_query(self, query, history):
        history = self.langchain_utils_obj.submit_bot_query(query, history)
        return ("", history) + (disable_btn,) * 4
    

    # Interface to get the response from the chatbot
    def get_bot_response(self, history):
        # Get farmer profile
        farmer_profile = self.get_farmer_profile()

        # Translate Indic language query input to English for LLM and down-the-line tasks processing
        query = history[-1][0]
        logger.info(f"Query: {query}")
        query = self.translator_utils_obj.get_indic_google_translate(text=query, language="English")
        logger.info(f"Query coverted to English is: {query}")
        
        # Get chatbot response
        response, history = self.langchain_utils_obj.get_bot_response(history, farmer_profile)
        
        # Translate English response to the Indic langauge
        if self.query_input_language != "English":
            response = self.translator_utils_obj.get_indic_google_translate(text=response, language=self.query_input_language)
            logger.info(f"Response coverted to {self.query_input_language} is: {response}")
        
        for char in response:
            history[-1][1] += char
            time.sleep(0.01)
            yield [history] + [enable_btn,] * 4


    def get_asr_output(self, audio_file='x.mp3', language='English'):
        return self.langchain_utils_obj.get_asr_output(audio_file, language)


    # Interface to clear the chatbot history
    def clear_history(self):
        greeting_message = self.translator_utils_obj.get_indic_google_translate(constants_utils.GREETING_MESSAGE, self.query_input_language)
        return ("", [("", greeting_message),]) + (disable_btn,) * 4
    

    # Interface to get the Indic language translation of the given input query
    def get_indic_google_translate(self, eng_ans, language="Hindi"):
        return self.translator_utils_obj.get_indic_google_translate(
            eng_ans, language
        )
