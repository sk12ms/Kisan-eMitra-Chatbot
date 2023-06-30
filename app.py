import argparse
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
        return self.pm_kisan_obj.get_greeting_message()
    

    def upvote_last_response(self):
        return self.pm_kisan_obj.get_upvote_last_response()


    def downvote_last_response(self):
        return self.pm_kisan_obj.get_downvote_last_response()


    def regenerate_http_bot(self):
        return self.pm_kisan_obj.get_regenerate_http_bot()


    def load_demo(self, url_params):
        return (
            gr.Chatbot.update(visible=True),
            gr.Textbox.update(visible=True),
            gr.Row.update(visible=True)
        )


    def enable_btn(self, upvote, downvote, regenerate, clear):
        upvote.update(interactive=True)
        downvote.update(interactive=True)
        regenerate.update(interactive=True)
        clear.update(interactive=True)


    def click_handler_for_language_selection(self, language="Hindi"):
        # Set query input language in langchain_utils_obj
        self.pm_kisan_obj.set_query_input_language(language)

    
    def click_handler_for_get_indic_translation(self, eng_ans, language="Hindi"):
        return self.pm_kisan_obj.get_indic_google_translate(eng_ans, language)


def build_demo():
    with gr.Blocks(title='PM Kisan', theme=gr.themes.Soft()) as demo:
        dom = DomState()

        state = gr.State()
        
        #############################################################################
        # Chatbot
        #############################################################################
        with gr.Row():
            with gr.Column():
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

                chatbot = gr.Chatbot(
                    value=dom.greeting_message,
                    elem_id="chatbot"
                ).style(height=650)
                
                query = gr.Textbox(
                    show_label=False,
                    placeholder="Type questions and press enter",
                ).style(container=False)

        
        with gr.Row() as button_row:
            clear = gr.Button(value="🗑️  Clear history", interactive=False)
            upvote = gr.Button(value="👍  Upvote", interactive=False)
            downvote = gr.Button(value="👎  Downvote", interactive=False)
            # flag = gr.Button(value="⚠️  Flag", interactive=False)
            regenerate = gr.Button(value="🔄  Regenerate", interactive=False)


        # Register listeners
        btn_list = [clear, upvote, downvote, regenerate]

        # Clear history
        clear.click(
            dom.pm_kisan_obj.clear_history,
            None,
            [query, chatbot] + btn_list
        )

        # Upvote the answer
        upvote.click(dom.upvote_last_response,
            [state],
            [query, upvote, downvote, regenerate]
        )

        # Downvote the answer
        downvote.click(dom.downvote_last_response,
            [state],
            [query, upvote, downvote, regenerate]
        )

        # Regenerate the answer
        regenerate.click(dom.regenerate_http_bot,
            [state],
            [query, chatbot] + btn_list
        ).then(
            dom.pm_kisan_obj.get_bot_response,
            [chatbot],
            [chatbot] + btn_list,
        )

        
        # Submit the query to get the answer by chatbot
        query.submit(
            dom.pm_kisan_obj.submit_bot_query,
            [query, chatbot],
            [query, chatbot] + btn_list
        ).then(dom.pm_kisan_obj.langchain_utils_obj.get_bot_response,
            [chatbot],
            [chatbot] + btn_list
        )

        # NOTE This is just a temp variable which is needed for demo.load call
        url_params = gr.JSON(visible=False)

        # Load gradio demo
        demo.load(dom.load_demo, [url_params], [
            chatbot, query, button_row],
        )

    return demo



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    
    parser.add_argument("--host", type=str, default="0.0.0.0")
    
    parser.add_argument("--port", type=int)
    
    parser.add_argument(
        "--share",
        action="store_false",
        help="Whether to generate a public, shareable link.",
    )

    parser.add_argument(
        "--controller-url",
        type=str,
        default="http://localhost:21001",
        help="The address of the controller.",
    )

    parser.add_argument(
        "--concurrency-count",
        type=int,
        default=10,
        help="The concurrency count of the gradio queue.",
    )

    parser.add_argument(
        "--gradio-auth-path",
        type=str,
        help='Set the gradio authentication file path. The file should contain one or more user:password pairs in this format: "u1:p1,u2:p2,u3:p3"',
        default=None,
    )

    args = parser.parse_args()
    logger.info(f"args: {args}")

    # Launch the demo
    demo = build_demo()
    demo.queue(
        concurrency_count=args.concurrency_count, status_update_rate=10, api_open=False
    ).launch(
        server_name=args.host,
        server_port=args.port,
        share=args.share,
        max_threads=200
    )

