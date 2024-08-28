import argparse
import random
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
        self.user_id = random.choice(
            [
                19877818,
                77536629,
                27918510,
                46572514,
                29123085,
                7939825,
                26119179,
                913112,
                7533641,
                19801917,
            ]
        )
        self.pm_kisan_obj = pm_kisan.PM_KISAN(self.user_id)
        self.router_obj = router.Router()

    def get_greeting_message(self):
        greeting_message = self.pm_kisan_obj.get_greeting_message()
        return [
            (None, greeting_message),
        ]

    def clear_history(self, language, session_id):
        self.router_obj.clear_router_history(session_id)
        greeting_message = self.pm_kisan_obj.post_process_response(
            response=constants_utils.GREETING_MESSAGE
        )
        greeting_message = self.pm_kisan_obj.get_indic_google_translate(
            text=greeting_message,
            source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
            target_language=language,
        )
        return [
            "",
            [
                ("", greeting_message),
            ],
        ] + [
            disable_btn,
        ] * 3

    def clear_audios(self):
        return [None] * 2

    def submit_bot_query(self, query, history, language):
        return (
            self.pm_kisan_obj.submit_bot_query(query, history, language)
            + [
                disable_btn,
            ]
            * 3
        )

    def get_bot_response(self, history, language, scheme_name, session_id):
        query_intent_response_json = self.router_obj.get_bot_response(
            query=history[-1][0],
            user_id=self.user_id,
            session_id=session_id,
            language=language,
            scheme_name=scheme_name,
        )

        history[-1][1] = query_intent_response_json["response"]
        return [history] + [enable_btn] * 3
        # # Stream response like ChatGPT
        # for char in query_intent_response_json["response"]:
        #     history[-1][1] += char
        #     time.sleep(constants_utils.CHATBOT_STREAMING_SLEEP_TIME)
        #     yield [history] + [
        #         enable_btn,
        #     ] * 3

    def click_handler_for_most_frequently_query_faqs(
        self, faq_type, id, history, language, session_id
    ):
        _, history = self.pm_kisan_obj.submit_bot_query(
            constants_utils.MOST_FREQUENT_QUERIES[id][0]
            if faq_type == "mfaqs"
            else constants_utils.FAQs[id][0],
            history,
            language,
        )

        query_intent_response_json = self.router_obj.get_bot_response(
            query=history[-1][0],
            user_id=self.user_id,
            session_id=session_id,
            language=language,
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

    def get_asr_output(self, audio_file="x.mp3", language="English"):
        try:
            if audio_file is None:
                return ""
            return self.pm_kisan_obj.get_asr_output(audio_file, language)
        except AttributeError:
            raise gr.Error(
                "Please provide a valid audio file. Please speak your query again."
            )
            # return "Please provide a valid audio file."

    def text_to_speech(self, user_audio, history, language):
        try:
            tts_reponse = self.pm_kisan_obj.text_to_speech(
                user_audio, history[-1][1], language
            )
            transcribed_audio = [None, tts_reponse] + [
                enable_btn,
            ] * 3
        except AttributeError:
            raise gr.Error(
                "Could not able to convert the response back into the audio format. Please try again later!"
            )
        return transcribed_audio

    def click_handler_for_language_selection(self, history, language):
        """
        Translate current session chat history into the user selected language
        """
        logger.info(f"Selected language: {language}")
        translated_history = []
        for hist in history:
            query = (
                self.pm_kisan_obj.get_indic_google_translate(
                    hist[0],
                    source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
                    target_language=language,
                )
                if hist[0]
                else ""
            )
            response = (
                self.pm_kisan_obj.get_indic_google_translate(
                    hist[1],
                    source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
                    target_language=language,
                )
                if hist[1]
                else ""
            )
            translated_history.append([query, response])
        return [translated_history] + [
            disable_btn,
        ] * 3

    def click_handler_for_most_frequently_queries_faqs_on_language_selection(
        self, language
    ):
        # Get mfaqs into the selected language
        mfaqs = constants_utils.MOST_FREQUENT_QUERIES
        faqs = constants_utils.FAQs
        return [gr.Dataset.update(samples=mfaqs), gr.Dataset.update(samples=faqs)]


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
        # Select the language & Input format (Text, Audio)
        with gr.Row():
            # Select the language
            language = gr.Dropdown(
                list(constants_utils.INDIC_LANGUAGES.keys()),
                label="Select language",
                value=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
            )

            scheme = gr.Dropdown(
                constants_utils.VALID_SCHEME_INPUTS,
                label="Select scheme name",
                value=constants_utils.VALID_SCHEME_INPUTS[0],
                interactive=True,
            )

            session_id = gr.Textbox(
                value="emitra", label="Select session name", interactive=True
            )

            # Select the input format (Text, Audio)
            input_format = gr.Radio(
                [
                    "Text",
                    "Audio",
                ],
                label="Select input format",
                value="Text",
            )

        # Chatbot window
        chatbot = gr.Chatbot(
            value=dom.get_greeting_message, elem_id="chatbot", label="Chatbot window"
        ).style(height=400)

        # if query is in the AUDIO recorded format
        with gr.Column(visible=False) as colAudio:
            user_audio = gr.Audio(
                source="microphone", type="filepath", label="Speak Your Query"
            )

            transcribed_query = gr.Textbox(
                label="Transcribed query",
                placeholder="Transcribed query would appear here",
                interactive=False,
                visible=False,
            ).style(container=False)

            # Automatically convert the audio into text after the user stops recording the query
            user_audio.change(
                fn=dom.get_asr_output,
                inputs=[user_audio, language],
                outputs=transcribed_query,
            )

            response_audio = gr.Audio(autoplay=True, label="Response audio")

            with gr.Row() as button_row:
                clear_history = gr.Button(value="🗑️ Clear history", interactive=True)
                upvote = gr.Button(value="👍 Upvote", interactive=False)
                downvote = gr.Button(value="👎 Downvote", interactive=False)
                harmful_unethical = gr.Button(
                    value="⛔️ Harmful or Unethical", interactive=False
                )

            # Register listeners
            btn_list = [upvote, downvote, harmful_unethical]

            # Audio query submission
            transcribed_query.change(
                dom.submit_bot_query,
                [transcribed_query, chatbot, language],
                [transcribed_query, chatbot] + btn_list,
            ).then(
                dom.get_bot_response,
                [chatbot, language, scheme, session_id],
                [chatbot] + btn_list,
            ).then(
                dom.text_to_speech,
                [user_audio, chatbot, language],
                [user_audio, response_audio] + btn_list,
            )

            # Clear chatbot history and audio recordings
            clear_history.click(
                dom.clear_history,
                [language, session_id],
                [transcribed_query, chatbot] + btn_list,
            ).then(dom.clear_audios, [], [user_audio, response_audio])

            # Feedback submission
            # Upvote the answer
            upvote.click(fn=dom.upvote_response, outputs=[transcribed_query] + btn_list)

            # Downvote the answer
            downvote.click(
                fn=dom.downvote_response, outputs=[transcribed_query] + btn_list
            )

            # Harmful or Unethical answer
            harmful_unethical.click(
                fn=dom.harmful_unethical_response,
                outputs=[transcribed_query] + btn_list,
            )

            # Automatically change the current session language upon change in the language selection
            language.change(
                dom.click_handler_for_language_selection,
                [chatbot, language],
                [chatbot] + btn_list,
            )

        # if query is in the TEXT format
        with gr.Column(visible=True) as colText:
            # Query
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
                inputs=[mfaqs_type, mfaqs, chatbot, language, session_id],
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
                inputs=[faqs_type, faqs, chatbot, language, session_id],
                outputs=[query, chatbot] + btn_list,
            )

            # Text query submission
            query.submit(
                dom.submit_bot_query,
                [query, chatbot, language],
                [query, chatbot] + btn_list,
            ).then(
                dom.get_bot_response,
                [chatbot, language, scheme, session_id],
                [chatbot] + btn_list,
            )

            # Clear history
            clear_history.click(
                dom.clear_history, [language, session_id], [query, chatbot] + btn_list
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

            # Automatically change the current session language upon change in the language selection
            language.change(
                dom.click_handler_for_language_selection,
                [chatbot, language],
                [chatbot] + btn_list,
            ).then(
                dom.click_handler_for_most_frequently_queries_faqs_on_language_selection,
                inputs=language,
                outputs=[mfaqs, faqs],
            )

        # Radio button selection event trigger
        input_format.change(
            fn=dom.select_widget,
            inputs=input_format,
            outputs=[colText, colAudio],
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
