import argparse
import os
import warnings

import gradio as gr
from main import MAIN

import constants

warnings.filterwarnings("ignore")


class DomState:
    def __init__(self):
        self.main = MAIN()

    def select_widget(self, choice):
        if choice == "Generate Questions":
            return [gr.update(visible=True)] + [gr.update(visible=False)] * 4

        elif choice == "Generate Response":
            return [gr.update(visible=False), gr.update(visible=True)] + [
                gr.update(visible=False)
            ] * 3

        elif choice == "Analyse PDFs For FAQs":
            return (
                [gr.update(visible=False)] * 2
                + [gr.update(visible=True)]
                + [gr.update(visible=False)] * 2
            )

        elif choice == "Add A Question To The Knowledge Base":
            return [gr.update(visible=False)] * 3 + [
                gr.update(visible=True),
                gr.update(visible=False),
            ]

        elif choice == "Add Questions CSV To The Knowledge Base":
            return [gr.update(visible=False)] * 4 + [gr.update(visible=True)]

        else:
            return [gr.update(visible=True)] + [gr.update(visible=False)] * 4

    def enable_elements(self, password):
        global user_password, global_password
        if password == global_password:
            return [gr.update(visible=True)] * 7 + [
                gr.update(
                    visible=True,
                    choices=[
                        "Generate Questions",
                        "Generate Response",
                        "Analyse PDFs For FAQs",
                        "Add A Question To The Knowledge Base",
                        "Add Questions CSV To The Knowledge Base",
                    ],
                )
            ]
        elif password == user_password:
            return [gr.update(visible=False)] * 7 + [
                gr.update(
                    visible=True,
                    choices=[
                        "Generate Questions",
                        "Generate Response",
                        "Analyse PDFs For FAQs",
                    ],
                )
            ]
        else:
            return [gr.update(visible=False)] * 7 + [gr.update(visible=False)]

    def get_prompt(self, prompt_type):
        return constants.PROMPTS[prompt_type]

    def get_questions_from_generation(self, inspiration, num, prompt=None):
        return self.main.get_questions_from_generation(
            inspiration=inspiration, num=num, prompt=prompt
        )

    def get_response_from_generation(self, inspiration_question, inspiration_response):
        return self.main.get_response_from_generation(
            inspiration_question=inspiration_question,
            inspiration_response=inspiration_response,
        )

    def generate_pdf_faqs(self, source):
        df = self.main.generate_pdf_faqs(source)
        df.to_csv("generated-question-answers.csv", index=False)
        return "generated-question-answers.csv", df

    def get_filenames(self, path=constants.KNOWLEDGE_BASE_PATH):
        return gr.update(choices=os.listdir(path))

    def add_qa_pair_to_knowledge(self, path, filename, query_intent, question, answer):
        return self.main.add_qa_pair_to_knowledge(
            path, filename, query_intent, question, answer
        )

    def add_csv_to_knowledge(self, path, filename, source):
        return self.main.add_csv_to_knowledge(path, filename, source)

    def get_tokens(self):
        return self.main.get_tokens()

    def reset_tokens(self):
        return self.main.reset_tokens()


##########################################################################################
######### Gradi Demo UI #########
def build_demo():
    with gr.Blocks(title="Kisan-eMitra GenAI Portal", theme=gr.themes.Soft()) as demo:
        dom = DomState()

        with gr.Row():
            password = gr.Textbox(
                label="Enter password to become a user/admin",
                type="password",
                interactive=True,
            )

        with gr.Row():
            input_radio = gr.Radio(
                [
                    "Generate Questions",
                    "Generate Response",
                    "Analyse PDFs For FAQs",
                ],
                label="Select task",
                value=None,
                visible=False,
            )

        with gr.Column(visible=False) as colGen:
            prompt_type = gr.Dropdown(
                choices=list(constants.PROMPTS.keys()),
                label="Select generation type",
                value=list(constants.PROMPTS.keys())[0],
            )

            prompt = gr.Textbox(
                label="Question generation prompt",
                placeholder="Your prompt to generate a question",
                value=constants.PROMPTS[list(constants.PROMPTS.keys())[0]],
                visible=False,
                interactive=False,
            )

            num = gr.Dropdown(
                list(range(1, 11)),
                label="Select number of questions to generate",
                value=5,
            )

            question_inspiration = gr.Textbox(
                label="Question inspiration",
                placeholder="Type your prompt here and press enter",
                interactive=True,
            )

            output_question = gr.Textbox(
                label="Questions generated",
                placeholder="Generated questions would be shown here",
                interactive=False,
            )

            prompt_type.change(dom.get_prompt, inputs=prompt_type, outputs=prompt)

            question_inspiration.submit(
                dom.get_questions_from_generation,
                inputs=[question_inspiration, num, prompt],
                outputs=output_question,
            )

        with gr.Column(visible=False) as colRes:
            corresponding_question = gr.Textbox(
                label="Question inspiration",
                placeholder="Type your response's corresponding question, leave empty is no question is present",
                interactive=True,
            )

            response_inspiration = gr.Textbox(
                label="Response inspiration",
                placeholder="Type your prompt here and press enter",
                interactive=True,
            )

            output_response = gr.Textbox(
                label="Response generated",
                placeholder="Generated response would be shown here",
                interactive=False,
            )

            response_inspiration.submit(
                dom.get_response_from_generation,
                inputs=[corresponding_question, response_inspiration],
                outputs=output_response,
            )

        with gr.Column(visible=False) as colDoc:
            document = gr.File(label="Add a scheme document to generate questions")
            load = gr.Button("Load PDF File")

            questions = gr.File(label="Question-Answers Generated", interactive=False)

            questions_df = gr.DataFrame(
                label="Question-Answers Generated",
                interactive=False,
                col_count=2,
                wrap=True,
            )

            load.click(
                fn=dom.generate_pdf_faqs,
                inputs=document,
                outputs=[questions, questions_df],
            )

        with gr.Column(visible=False) as colAddQA:
            pair_filepath = gr.Textbox(
                label="File path to add the knowledge base to",
                placeholder="Your path to knowledge base",
                value=constants.KNOWLEDGE_BASE_PATH,
            )

            pair_json_file = gr.Dropdown(
                label="File to add questions to",
                value=None,
                choices=os.listdir(constants.KNOWLEDGE_BASE_PATH),
                interactive=True,
            )

            query_intent = gr.Textbox(
                label="Intent to add to knowledge base", interactive=True
            )

            question = gr.Textbox(
                label="Question to add to knowledge base", interactive=True
            )

            answer = gr.Textbox(
                label="Answer to add to knowledge base", interactive=True
            )

            add_pair_knowledge = gr.Button("Add to Knowledge Base")

            pair_message = gr.Textbox(
                label="Your knowledge updation status",
                placeholder="Your status of addition to the knowledge base will be shown here",
                interactive=False,
            )

            pair_filepath.submit(
                fn=dom.get_filenames, inputs=pair_filepath, outputs=pair_json_file
            )

            add_pair_knowledge.click(
                fn=dom.add_qa_pair_to_knowledge,
                inputs=[pair_filepath, pair_json_file, query_intent, question, answer],
                outputs=pair_message,
            )

        with gr.Column(visible=False) as colAddCSV:
            csv_filepath = gr.Textbox(
                label="File path to add the knowledge base to",
                placeholder="Your path to knowledge base",
                value=constants.KNOWLEDGE_BASE_PATH,
            )

            csv_json_file = gr.Dropdown(
                label="File to add questions to",
                value=None,
                choices=os.listdir(constants.KNOWLEDGE_BASE_PATH),
                interactive=True,
            )

            qa_csv = gr.File()

            add_csv_knowledge = gr.Button("Add to Knowledge Base")

            csv_message = gr.Textbox(
                label="Your knowledge updation status",
                placeholder="Your status of addition to the knowledge base will be shown here",
                interactive=False,
            )

            csv_filepath.submit(
                fn=dom.get_filenames, inputs=csv_filepath, outputs=csv_json_file
            )

            add_csv_knowledge.click(
                fn=dom.add_csv_to_knowledge,
                inputs=[csv_filepath, csv_json_file, qa_csv],
                outputs=csv_message,
            )

        with gr.Row():
            custom_prompt_tokens = gr.Textbox(
                label="Prompt Tokens Used", interactive=False, visible=False
            )
            custom_completion_tokens = gr.Textbox(
                label="Completion Tokens Used", interactive=False, visible=False
            )
            custom_total_tokens = gr.Textbox(
                label="Total Tokens Used", interactive=False, visible=False
            )
            custom_cost = gr.Textbox(
                label="Cost of Tokens", interactive=False, visible=False
            )

        with gr.Row():
            custom_get = gr.Button("Get Tokens Used", visible=False)
            custom_reset = gr.Button("Reset Tokens Used", visible=False)

        output_question.change(
            dom.get_tokens,
            outputs=[
                custom_prompt_tokens,
                custom_completion_tokens,
                custom_total_tokens,
                custom_cost,
            ],
        )

        output_response.change(
            dom.get_tokens,
            outputs=[
                custom_prompt_tokens,
                custom_completion_tokens,
                custom_total_tokens,
                custom_cost,
            ],
        )

        questions_df.change(
            dom.get_tokens,
            outputs=[
                custom_prompt_tokens,
                custom_completion_tokens,
                custom_total_tokens,
                custom_cost,
            ],
        )

        custom_get.click(
            dom.get_tokens,
            outputs=[
                custom_prompt_tokens,
                custom_completion_tokens,
                custom_total_tokens,
                custom_cost,
            ],
        )

        custom_reset.click(
            dom.reset_tokens,
            outputs=[
                custom_prompt_tokens,
                custom_completion_tokens,
                custom_total_tokens,
                custom_cost,
            ],
        )

        # Radio button selection event trigger
        input_radio.change(
            fn=dom.select_widget,
            inputs=input_radio,
            outputs=[colGen, colRes, colDoc, colAddQA, colAddCSV],
        )

        password.submit(
            dom.enable_elements,
            inputs=password,
            outputs=[
                prompt,
                custom_prompt_tokens,
                custom_completion_tokens,
                custom_total_tokens,
                custom_cost,
                custom_get,
                custom_reset,
                input_radio,
            ],
        )

    return demo


parser = argparse.ArgumentParser(description="Kisan E Mitra Argument Parser")
parser.add_argument("--user_password", "-u", type=str, default="abc")
parser.add_argument("--admin_password", "-a", type=str, default="abc123")
args = parser.parse_args()
user_password = args.user_password
global_password = args.admin_password

demo = build_demo()
demo.launch(server_name="0.0.0.0", server_port=7860)
