import argparse
import time
import warnings

import gradio as gr

import src.constants as constants_utils
import src.pm_kisan as pm_kisan
import src.router as router
from src.logger_utils import logger

warnings.filterwarnings("ignore")
logger = logger.getLogger(__name__)

# Enable/Disable gradio buttons
enable_btn = gr.Button.update(interactive=True)
disable_btn = gr.Button.update(interactive=False)


class DomState:
    def __init__(self):
        self.user_id = 1
        self.pm_kisan_obj = pm_kisan.PM_KISAN()
        self.router_obj = router.Router()

    def get_greeting_message(self):
        greeting_message = self.pm_kisan_obj.get_greeting_message()
        return [
            (None, greeting_message),
        ]

    def clear_history(self, session_id):
        self.router_obj.clear_router_history(session_id)
        return [
            "",
            [
                ("", constants_utils.GREETING_MESSAGE),
            ],
        ] + [
            disable_btn,
        ] * 3

    def submit_bot_query(self, query, history):
        return (
            self.pm_kisan_obj.submit_bot_query(query, history)
            + [
                disable_btn,
            ]
            * 3
        )

    def get_bot_response(self, history, scheme_name, session_id):
        query_intent_response_json = self.router_obj.get_bot_response(
            query=history[-1][0],
            user_id=self.user_id,
            session_id=session_id,
            scheme_name=scheme_name,
        )

        history[-1][1] = query_intent_response_json["response"]
        return [history] + [enable_btn] * 3

    def click_handler_for_most_frequently_query_faqs(
        self, faq_type, id, history, session_id
    ):
        _, history = self.pm_kisan_obj.submit_bot_query(
            constants_utils.MOST_FREQUENT_QUERIES[id][0]
            if faq_type == "mfaqs"
            else constants_utils.FAQs[id][0],
            history,
        )

        query_intent_response_json = self.router_obj.get_bot_response(
            query=history[-1][0],
            user_id=self.user_id,
            session_id=session_id,
            scheme_name="PM Kisan",
        )

        history[-1][1] = ""
        # Stream response like ChatGPT
        for char in query_intent_response_json["response"]:
            history[-1][1] += char
            time.sleep(constants_utils.CHATBOT_STREAMING_SLEEP_TIME)
            yield [_, history] + [
                enable_btn,
            ] * 3

    def upvote_response(self):
        self.pm_kisan_obj.response_feedback("Upvote answer")
        return [""] + [
            disable_btn,
        ] * 3

    def downvote_response(self):
        self.pm_kisan_obj.response_feedback("Downvote answer")
        return [""] + [
            disable_btn,
        ] * 3

    def harmful_unethical_response(self):
        self.pm_kisan_obj.response_feedback("Harmful or Unethical answer")
        return [""] + [
            disable_btn,
        ] * 3

    def load_demo(self):
        return (
            gr.Chatbot.update(visible=True),
            gr.Textbox.update(visible=True),
            gr.Row.update(visible=True),
        )

    def enable_btn(self, upvote, downvote, regenerate):
        upvote.update(interactive=True)
        downvote.update(interactive=True)
        regenerate.update(interactive=True)

    def select_widget(self, choice):
        if choice == "Text":
            return [gr.update(visible=True), gr.update(visible=False)]

        elif choice == "Audio":
            return [gr.update(visible=False), gr.update(visible=True)]

        else:
            return gr.update(visible=False)


##########################################################################################
######### Gradi Demo UI #########
def build_demo():
    with gr.Blocks(title="PM Kisan", theme=gr.themes.Soft()) as demo:
        dom = DomState()

        # PM Kisan logo
        gr.Image(constants_utils.logo_filepath, shape=(5, 5))

        #############################################################################
        # Chatbot
        #############################################################################
        with gr.Row():
            scheme = gr.Dropdown(
                constants_utils.VALID_SCHEME_INPUTS,
                label="Select scheme name",
                value=constants_utils.VALID_SCHEME_INPUTS[0],
                interactive=True,
            )

            session_id = gr.Textbox(
                value="emitra", label="Select session name", interactive=True
            )

        # Chatbot window
        chatbot = gr.Chatbot(
            value=dom.get_greeting_message, elem_id="chatbot", label="Chatbot window"
        ).style(height=400)

        query = gr.Textbox(
            label="Query",
            placeholder="Type your query here and press enter",
        ).style(container=False)

        # Clear history & feedback buttons
        with gr.Row() as button_row:
            clear_history = gr.Button(value="🗑️  Clear history", interactive=True)
            upvote = gr.Button(value="👍  Upvote", interactive=False)
            downvote = gr.Button(value="👎  Downvote", interactive=False)
            harmful_unethical = gr.Button(
                value="⛔️ Harmful or Unethical", interactive=False
            )

        # Register listeners
        btn_list = [upvote, downvote, harmful_unethical]

        # Show most frequently asked queries by the farmers
        mfaqs = gr.Dataset(
            label="Most frequently asked queries by farmers",
            samples=constants_utils.MOST_FREQUENT_QUERIES,
            components=[query],
            type="index",
            samples_per_page=20,
        )

        # Invisible textbox to pass the type of faqs to click_handler_for_most_frequently_query_faqs
        mfaqs_type = gr.Textbox(value="mfaqs", visible=False)

        # Event listner on click
        mfaqs.click(
            fn=dom.click_handler_for_most_frequently_query_faqs,
            inputs=[mfaqs_type, mfaqs, chatbot, session_id],
            outputs=[query, chatbot] + btn_list,
        )

        # Show general FAQs about the PM Kisan scheme, benefits, registration, and guidelines
        faqs = gr.Dataset(
            label="General FAQs about the PM Kisan scheme, benefits, registration, and guidelines",
            samples=constants_utils.FAQs,
            components=[query],
            type="index",
            samples_per_page=20,
        )

        # Invisible textbox to pass the type of faqs to click_handler_for_most_frequently_query_faqs
        faqs_type = gr.Textbox(value="faqs", visible=False)

        # Event listner on click
        faqs.click(
            fn=dom.click_handler_for_most_frequently_query_faqs,
            inputs=[faqs_type, faqs, chatbot, session_id],
            outputs=[query, chatbot] + btn_list,
        )

        # Text query submission
        query.submit(
            dom.submit_bot_query,
            [query, chatbot],
            [query, chatbot] + btn_list,
        ).then(
            dom.get_bot_response,
            [chatbot, scheme, session_id],
            [chatbot] + btn_list,
        )

        # Clear history
        clear_history.click(
            dom.clear_history, [session_id], [query, chatbot] + btn_list
        )

        # Feedback submission
        # Upvote the answer
        upvote.click(fn=dom.upvote_response, outputs=[query] + btn_list)

        # Downvote the answer
        downvote.click(fn=dom.downvote_response, outputs=[query] + btn_list)

        # Harmful or Unethical answer
        harmful_unethical.click(
            fn=dom.harmful_unethical_response, outputs=[query] + btn_list
        )

        # Load gradio demo
        demo.load(
            dom.load_demo,
            [],
            [chatbot, query, button_row],
        )

    return demo


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--host", type=str, default="0.0.0.0")

    parser.add_argument("--port", type=int, default=7870)

    parser.add_argument(
        "--share",
        default=False,
        help="Whether to generate a public, shareable link.",
    )

    parser.add_argument(
        "--concurrency-count",
        type=int,
        default=10,
        help="The concurrency count of the gradio queue.",
    )

    args = parser.parse_args()
    logger.info(f"args: {args}")

    # Launch the demo
    demo = build_demo()
    demo.queue(
        concurrency_count=args.concurrency_count, status_update_rate=10, api_open=False
    ).launch(
        server_name=args.host, server_port=args.port, share=args.share, max_threads=10
    )
