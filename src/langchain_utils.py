from langchain.chains.summarize import load_summarize_chain
from langchain.docstore.document import Document

from langchain import HuggingFacePipeline
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from langchain import PromptTemplate, LLMChain
from langchain.memory import ConversationBufferWindowMemory

import logging
logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

import warnings
warnings.filterwarnings('ignore')


# Voice assistant: https://python.langchain.com/en/latest/use_cases/chatbots/voice_assistant.html


class LANGCHAIN_UTILS:
    def __init__(
        self
    ):
        # Clear CUDA cache
        torch.cuda.empty_cache()

        # Initialize Custom LLM
        self.model_name = "tiiuae/falcon-7b-instruct"
        
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            trust_remote_code=True,
            torch_dtype=torch.bfloat16,
            device_map="auto",
        )

        self.pipeline = pipeline(
            "text-generation", # task
            model=self.model,
            tokenizer=self.tokenizer,
            torch_dtype=torch.bfloat16,
            trust_remote_code=True,
            # load_in_4bit=True,
            device_map="auto",
            max_length=200,
            do_sample=True,
            top_k=10,
            num_return_sequences=1,
            eos_token_id=self.tokenizer.eos_token_id
        )

        self.llm = HuggingFacePipeline(pipeline=pipeline, model_kwargs={'temperature': 0})


        # Global history
        self.global_history = [
            {
                "role": "system",
                "content": "You are a helpful AI assistant. You can converse in English. You are supposed to answer your questions only about grievances raised by the farmers. You should have knowledge about how to resolve the grievance query. Grievance query could be regarding Aadhar details not updated, Bank Account number is not Correct, Installment not received, Payment failure, Online Application is pending for Approval, Gender is not correct, etc. If you don't know the answer or any question not related to any of these grievance query type, just say that you don't know, don't try to make up an answer."
            }
        ]

        self.template = """Assistant is a large language model.

            Assistant is designed to be able to assist with a wide range of tasks, from answering simple questions to providing in-depth explanations and discussions on a wide range of topics. As a language model, Assistant is able to generate human-like text based on the input it receives, allowing it to engage in natural-sounding conversations and provide responses that are coherent and relevant to the topic at hand.

            Assistant is constantly learning and improving, and its capabilities are constantly evolving. It is able to process and understand large amounts of text, and can use this knowledge to provide accurate and informative responses to a wide range of questions. Additionally, Assistant is able to generate its own text based on the input it receives, allowing it to engage in discussions and provide explanations and descriptions on a wide range of topics.

            Overall, Assistant is a powerful tool that can help with a wide range of tasks and provide valuable insights and information on a wide range of topics. Whether you need help with a specific question or just want to have a conversation about a particular topic, Assistant is here to assist.

            Question: {human_input}
            Chatbot:"""

        self.history = self.global_history[:]


    def user(
        self,
        user_message,
        history
    ):
        history = history + [("Question: " + user_message, None)]
        # history = history + [[user_message, None]]
        return "", history

    
    # Get the context for the query. Context can come from DB or KB.
    def get_context_from_db(self, query):
        return f"Human: {query}"

    
    def get_llm_chain(self):
        prompt = PromptTemplate(
            input_variables=["human_input"],
            template=self.template
        )

        memory = ConversationBufferWindowMemory(k=3, return_messages=True, memory_key="chat_history",ai_prefix = "Chatbot")

        llm_chain = LLMChain(
            llm=self.llm,
            prompt=prompt,
            memory=memory,
            verbose=False
        )

        return llm_chain

    
    def get_answer_bot(self, query):
        content = self.get_context_from_db(query)
        llm_chain = self.get_llm_chain()
        import pdb; pdb.set_trace()
        result = llm_chain.run({"human_input" : query})
        result = result.strip()

        if "do not know" in result:
            return result, ""
            
        return result


    def bot(
        self,
        history
    ):
        import pdb; pdb.set_trace()
        query = history[-1][0]
        if len(query) <= 1:
            history[-1][1] = "Hi I'm AI assistant! Here to help you. Could you please elaborate more?"
        else:
            result = self.get_answer_bot(query)
            history[-1][1] = result 

        return history
    

    def clear_history(
        self
    ):
        self.history = self.global_history[:]
        return None


    def generate_prompt_template(
        self,
        prompt_type,
        input_variables
    ):
        prompt_template = ''

        if prompt_type == 'summarize':
            prompt_template = """Write a concise summary of the following:

            {text}

            SUMMARIZE IN ENGLISH:"""

        elif prompt_type == 'qa':
            prompt_template = """You are a helpful AI assistant. Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer. If the question is not related to the context, politely respond that you are tuned to only answer questions that are related to the context.

                {context}

                Question: {question}
                
                Answer in English:"""

            # Working good, but truncated answer
            prompt_template = """You are a helpful AI assistant. Use the following pieces of context to answer the question at the end. Start the answer by giving short summary and write the answer starting with Here are some of the key points:. Write each sentence separately with numbering. If you don't know the answer, just say that you don't know, don't try to make up an answer. If the question is not related to the context, politely respond that you are tuned to only answer questions that are related to the context.

                {context}

                Question: {question}

                Answer in English:"""


            prompt_template = """You are a helpful AI assistant. Use the following pieces of context to answer the question comprehensively at the end. Start the answer by giving short summary and write the answer starting with Here are some of the key points:. Write each sentence separately with numbering. If you don't know the answer, just say that you don't know, don't try to make up an answer. If the question is not related to the context, politely respond that you are tuned to only answer questions that are related to the context.

                {context}

                Question: {question}

                Answer in English:"""

        elif prompt_type == 'weather':
            prompt_template = """
                What would be the weather based on the below data:

                {text}
            """

        PROMPT = PromptTemplate(template=prompt_template, input_variables=input_variables)
        return PROMPT


    def get_textual_summary(
        self,
        text,
        chain_type="stuff",
        custom_prompt=True,
        prompt_type='summarize'
    ):
        texts = [text]
        docs = [Document(page_content=t) for t in texts[:3]]

        if custom_prompt:
            PROMPT = self.generate_prompt_template(
                prompt_type=prompt_type,
                input_variables=["text"]
            )
            chain = load_summarize_chain(self.llm, chain_type=chain_type, prompt=PROMPT)
        else:
            chain = load_summarize_chain(self.llm, chain_type=chain_type)

        text_summary = chain.run(docs)
        return text_summary
