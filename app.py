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

    
    def greeting_message(self):
        return [(None, constants_utils.GREETING_MESSAGE),]
    

    def upvote_last_response(self):
        pass

    def downvote_last_response(self):
        pass

    def regenerate_http_bot(self):
        pass


    def enable_btn(self, upvote, downvote, regenerate, clear):
        upvote.update(interactive=True)
        downvote.update(interactive=True)
        regenerate.update(interactive=True)
        clear.update(interactive=True)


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
    # Chatbot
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

            chatbot = gr.Chatbot(value=dom.greeting_message, elem_id="chatbot").style(height=650)
            msg = gr.Textbox(
                show_label=False,
                placeholder="Type questions and press enter",
            ).style(container=False)

    with gr.Row():
        upvote = gr.Button(value="👍  Upvote", interactive=False)
        downvote = gr.Button(value="👎  Downvote", interactive=False)
        # flag = gr.Button(value="⚠️  Flag", interactive=False)
        regenerate = gr.Button(value="🔄  Regenerate", interactive=False)
        clear = gr.Button(value="🗑️  Clear history", interactive=False)


    btn_list = [upvote, downvote, regenerate, clear]

    upvote.click(dom.upvote_last_response,
        [chatbot],
        [msg, upvote, downvote, regenerate]
    )

    downvote.click(dom.downvote_last_response,
        [chatbot],
        [msg, upvote, downvote, regenerate]
    )

    regenerate.click(dom.regenerate_http_bot,
        [chatbot],
        [chatbot, chatbot, msg] + btn_list
    )

    # clear = gr.Button("Clear")
    clear.click(
        dom.pm_kisan_obj.langchain_utils_obj.clear_history,
        None,
        chatbot,
        queue=False
    )
    #############################################################################

    response = msg.submit(
            dom.pm_kisan_obj.langchain_utils_obj.user,
            [msg, chatbot],
            [msg, chatbot],
            queue=False
        ).then(dom.pm_kisan_obj.langchain_utils_obj.bot,
            inputs=[chatbot],
            outputs=chatbot,
        )
    
        # .change(
        #     dom.enable_btn,
        #     [btn_list]
        # )

    # response.then(lambda: gr.Button.update(interactive=True), None, btn_list, queue=False)


demo.queue()
demo.launch(share=True)
