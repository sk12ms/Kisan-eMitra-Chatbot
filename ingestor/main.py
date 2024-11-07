import json
import os

import pandas as pd
from langchain_community.callbacks import get_openai_callback
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import ChatOpenAI
from logger import logger

import constants


class MAIN:
    def __init__(self):
        self.llm = ChatOpenAI(
            model_name=constants.LLM_MODEL_NAME,
            max_tokens=constants.LLM_RESPONSE_MAX_TOKENS,
            temperature=constants.LLM_TEMPERATURE,
        )

        self.prompt_token_counter = (
            self.completion_token_counter
        ) = self.total_cost_counter = 0

    def get_tokens(self):
        return (
            self.prompt_token_counter,
            self.completion_token_counter,
            self.prompt_token_counter + self.completion_token_counter,
            self.total_cost_counter,
        )

    def reset_tokens(self):
        self.prompt_token_counter = (
            self.completion_token_counter
        ) = self.total_cost_counter = 0
        return self.get_tokens()

    def get_llm_response(self, func, *args, **kwargs):
        with get_openai_callback() as cb:
            response = func(*args, **kwargs)
            cost = (
                cb.prompt_tokens * constants.LLM_MODEL_PROMPT_COST
                + cb.completion_tokens * constants.LLM_MODEL_COMPLETION_COST
            ) / 1000
            self.prompt_token_counter += cb.prompt_tokens
            self.completion_token_counter += cb.completion_tokens
            self.total_cost_counter += cost
            logger.info(
                f"Total tokens and cost utilised: {cb.prompt_tokens + cb.completion_tokens} tokens and {cost} $"
            )
            return response

    def get_questions_from_generation(self, inspiration, num=5, prompt=None):
        if prompt is None:
            prompt = constants.PROMPTS["QUESTION GENERATION"]
        prompt = prompt.format(inspiration=inspiration, num=num)
        response = self.get_llm_response(self.llm.predict, prompt)
        return response

    def get_response_from_generation(self, inspiration_question, inspiration_response):
        prompt = constants.RESPONSE_GENERATION_PROMPT.format(
            q=inspiration_question, a=inspiration_response
        )
        response = self.get_llm_response(self.llm.predict, prompt)
        return response

    def generate_pdf_faqs(self, source):
        filename = source.name
        docs = [d.page_content for d in PyPDFLoader(filename).load_and_split()]
        questions, answers, question_list = [], [], []

        for index in range(len((docs))):
            content = "\n".join(docs[index : index + 2])  # noqa: E203
            prompt = constants.KB_GENERATION_PROMPT.format(source=content)
            response = self.get_llm_response(self.llm.predict, prompt)
            question_list.append(response)
        response = "\n\n".join(question_list)
        response = response.split("\n\n")

        for pair in response:
            q_a = pair.strip().split("\n")
            if len(q_a) > 1:
                q, a = q_a[:2]
            else:
                q, a = q_a, ""

            if "Question - " == q[: len("Question - ")]:
                q = q[len("Question - ") :]  # noqa: E203
            if "Answer - " == a[: len("Answer - ")]:
                a = a[len("Answer - ") :]  # noqa: E203

            questions.append(q)
            answers.append(a)
        df = pd.DataFrame({"Questions": questions, "Answers": answers})
        return df

    def add_qa_pair_to_knowledge(self, path, filename, query_intent, question, answer):
        if not os.path.exists(path):
            return "Directory not found, please recheck your input"

        json_path = os.path.join(path, filename)
        if not os.path.exists(json_path) or os.path.splitext(json_path)[1] != ".json":
            return "JSON File not found, please recheck your input"

        json_files = [f for f in os.listdir(path) if os.path.splitext(f)[1] == ".json"]
        all_pairs = {}
        for file in json_files:
            with open(os.path.join(path, file), "r") as f:
                all_pairs[file] = json.load(f)

        qa_pair = {
            "query_intent": query_intent,
            "question": question,
            "response": answer,
        }

        for file, pairs in all_pairs.items():
            if qa_pair in pairs:
                return (
                    f"Question pair already found in file {file}, enter a new question"
                )

        all_pairs[filename].append(qa_pair)
        with open(json_path, "w") as f:
            json.dump(all_pairs[filename], f, indent=4)

        return "Your question has been successfully added to the knowledge base. Please ask a Kisan eMitra admin to train the model again."

    def add_csv_to_knowledge(self, path, filename, source):
        if not os.path.exists(path):
            return "Directory not found, please recheck your input"

        json_path = os.path.join(path, filename)
        if not os.path.exists(json_path) or os.path.splitext(json_path)[1] != ".json":
            return "JSON File not found, please recheck your input"

        json_files = [f for f in os.listdir(path) if os.path.splitext(f)[1] == ".json"]
        all_pairs = {}
        for file in json_files:
            with open(os.path.join(path, file), "r") as f:
                all_pairs[file] = json.load(f)

        df = pd.read_csv(source.name)
        if (
            "Questions" not in df.columns
            or "Answers" not in df.columns
            or "Question Intents" not in df.columns
        ):
            return "Please ensure your file has the columns Questions, Answers and Question Intents"
        questions, answers, intents = (
            df["Questions"].tolist(),
            df["Answers"].tolist(),
            df["Question Intents"].tolist(),
        )

        duplicate_count = 0
        for i in range(len(questions)):
            qa_pair = {
                "query_intent": intents[i],
                "question": questions[i],
                "response": answers[i],
            }

            duplicate_check = None
            for file, pairs in all_pairs.items():
                if qa_pair in pairs:
                    duplicate_count += 1
                    duplicate_check = file
                    break
            if duplicate_check:
                print(f"QA pair {qa_pair} found in file {duplicate_check}\n\n")
                continue

            all_pairs[filename].append(qa_pair)
            with open(json_path, "w") as f:
                json.dump(all_pairs[filename], f, indent=4)

        if duplicate_count == 0:
            return "Your questions has been successfully added to the knowledge base. Please ask a Kisan eMitra admin to train the model again."
        else:
            return f"Your questions has been successfully added to the knowledge base but {duplicate_count} were found duplicated and removed. Please ask a Kisan eMitra admin to train the model again."
