import gradio as gr
import src.pm_kisan as pm_kisan
import src.constants as constants_utils

import logging
logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

import warnings
warnings.filterwarnings('ignore')


class DomState:
    def __init__(
        self
    ):
        self.pm_kisan_obj = pm_kisan.PM_KISAN()


    def click_handler_for_language_selection(self, language="Hindi"):
        self.pm_kisan_obj.langchain_utils_obj.language = language
        logger.info(f"Language: {self.pm_kisan_obj.langchain_utils_obj.language}")

    
    def click_handler_for_get_indic_translation(self, eng_ans, language="Hindi"):
        self.indic_translation = (
            self.pm_kisan_obj.translator_utils_obj.get_indic_google_translate(
                eng_ans, language
            )
        )
        return self.indic_translation


with gr.Blocks(title='PM Kisan', theme=gr.themes.Soft()) as demo:
    dom = DomState()
    
    #############################################################################
    # Chatbot using Falcon LLM
    #############################################################################
    with gr.Row():
        with gr.Column(scale=0.85):
            # Select the language
            language = gr.Dropdown(
                list(constants_utils.INDIC_LANGUAGE.keys()),
                label="Select language",
                value=list(constants_utils.INDIC_LANGUAGE.keys())[0],
            )

            # Automatically change the current session language upon change in the language selection
            language.change(
                dom.click_handler_for_language_selection,
                language
            )

            chatbot = gr.Chatbot([], elem_id="chatbot").style(height=650)
            msg = gr.Textbox(
                show_label=False,
                placeholder="Type questions and press enter",
            ).style(container=False)
        
        response = msg.submit(
            dom.pm_kisan_obj.langchain_utils_obj.user,
            [msg, chatbot],
            [msg, chatbot],
            # queue=False
        ).then(dom.pm_kisan_obj.langchain_utils_obj.bot,
            chatbot,
            chatbot
        )

        # response.then(lambda: gr.update(interactive=True), None, [msg], queue=False)
        
        # .change(
        #     dom.click_handler_for_get_indic_translation,
        #     [msg, language],
        #     msg,
        # )

    with gr.Row():
        clear = gr.Button("Clear")
        clear.click(
            dom.pm_kisan_obj.langchain_utils_obj.clear_history, None, chatbot, queue=False)
    #############################################################################


# demo.queue()
demo.launch(share=True)
