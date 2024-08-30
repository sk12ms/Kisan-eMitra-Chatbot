import json
import os
import warnings
from datetime import datetime
from functools import partial
from itertools import chain, combinations

from llama_index.core.agent import ReActAgent
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.tools import FunctionTool
from llama_index.llms.ollama import Ollama

import src.constants as constants_utils
from src.logger_utils import logger
from src.pm_kisan import PM_KISAN
from src.prompts import react_system_prompt
from src.utils import timing

warnings.filterwarnings("ignore")

pm_kisan_obj = PM_KISAN()


def responses_list():
    docs = pm_kisan_obj.vector_utils_obj.load_documents(
        doc_filepath=constants_utils.VALID_RESPONSES_DATA_PATH, filter_on_scheme=False
    )
    docs.extend(
        pm_kisan_obj.vector_utils_obj.load_documents(
            doc_filepath=constants_utils.CONVERSATIONAL_RESPONSES_DATA_PATH,
            filter_on_scheme=False,
        )
    )
    all_responses = set([doc.metadata["response"] for doc in docs])

    schemes = constants_utils.VALID_SCHEME_NAMES
    # Wrong Scheme Selection
    for scheme_one in schemes:
        for scheme_two in schemes:
            if scheme_one != scheme_two:
                all_responses.add(
                    constants_utils.WRONG_SCHEME_RESPONSE.format(
                        found_scheme_name=scheme_one, scheme_name=scheme_two
                    )
                )

    # Multiple Scheme Query
    powerset = list(
        chain.from_iterable(
            combinations(schemes, r) for r in range(1, len(schemes) + 1)
        )
    )
    for options in powerset:
        all_responses.add(
            constants_utils.MULTIPLE_SCHEME_RESPONSE.format(
                found_scheme_name=", ".join(sorted(options)),
            )
        )
    return all_responses


all_responses = responses_list()


def answer(query, scheme_name="PM Kisan"):
    """
    Good for answering any query around government schemes, insurance, credit cards, etc. Scheme name(s) should be in the query. Do not use unless you have a question on schemes and ensure you frame it like a question. Return the output as it is.
    """
    if scheme_name == "General":
        scheme_name = "All Schemes"
    logger.info(f"Query: {query} for Scheme Name: {scheme_name}")

    if not query or len(query.strip()) == 0:
        logger.warning("Empty query!")
        response, query_intent = (
            constants_utils.ERROR_CODES["EMPTY_QUERY_ERROR"][1],
            "Invalid",
        )
    else:
        query_intent, response = pm_kisan_obj.get_response_from_vector_store(
            query=query, scheme_name=scheme_name
        )
    return response + f"\nIntent: {query_intent}"


def invalid(query):
    """
    Used to answer questions which are not about government schemes or questions which are invalid. Only use when you have a question that doesn't concern a government scheme in any way. Return the output as it is.
    """
    logger.info(f"Processing invalid query: {query}")
    if query.strip().isnumeric() and len(query.strip()) == 12:
        response, query_intent = (
            "Looks like you have entered your aadhar number. Please add more details about your query to help me understand you better.",
            "Invalid",
        )
    elif query.strip().isnumeric() and len(query.strip()) == 10:
        response, query_intent = (
            "Looks like you have entered your mobile number. Please add more details about your query to help me understand you better.",
            "Invalid",
        )
    else:
        query_intent, response = pm_kisan_obj.get_response_from_convo_vector_store(
            query
        )
    return response + f"\nIntent: {query_intent}"


class Router:
    def __init__(self):
        self.llm = Ollama(model="ajindal/llama3.1-storm:8b", request_timeout=60)
        self.tools = {}
        for scheme_name in constants_utils.VALID_SCHEME_INPUTS:
            scheme_name_fn = partial(answer, scheme_name=scheme_name)
            scheme_name_fn.__name__ = "answer"
            self.tools[scheme_name] = [
                FunctionTool.from_defaults(fn=scheme_name_fn, return_direct=True),
                FunctionTool.from_defaults(fn=invalid, return_direct=True),
            ]
        self.agent_memory_dict = {}

    def get_memory(self, session_id):
        """
        Fetches the memory of the conversation
        Parameters:
        session_id (str): Unique session id to keep track of conversation
        Returns:
        str: JSON representation of the memory
        """
        if constants_utils.MEMORY_SOURCE == "local":
            if session_id not in self.agent_memory_dict:
                self.update_memory(session_id)
            memory = self.agent_memory_dict[session_id]
        else:
            # TODO
            memory = None
            pass
        return memory

    def update_memory(
        self,
        session_id,
        memory=None,
    ):
        """
        Updates the memory of the conversation
        Parameters:
        session_id (str): Unique session id to keep track of conversation
        memory (str): Memory JSON to store
        Returns:
        str: JSON representation of the memory
        """
        if constants_utils.MEMORY_SOURCE == "local":
            self.agent_memory_dict[session_id] = memory
            reversed_keys = list(reversed(list(self.agent_memory_dict.keys())))
            keys_to_keep = reversed_keys[: constants_utils.CONCURRENT_USER_LIMIT]
            self.agent_memory_dict = {
                key: self.agent_memory_dict[key] for key in keys_to_keep
            }
        else:
            pass
            # TODO

    def get_agent(self, session_id, scheme_name):
        """
        Fetches a new agent for every new session id while keeping track of the seen ids

        Parameters:
        session_id (str): Unique session id to keep track of agents
        scheme_name (str): Scheme name for the agent

        Returns:
        ReActAgent: The agent to run the router with
        """
        memory = self.get_memory(session_id)
        chat_history = (
            ChatMemoryBuffer.from_string(memory).chat_store.store["chat_history"]
            if memory
            else None
        )
        agent = ReActAgent.from_tools(
            llm=self.llm,
            tools=self.tools[scheme_name],
            verbose=constants_utils.ROUTER_VERBOSE,
            chat_history=chat_history,
            system_prompt=react_system_prompt,
        )
        agent.update_prompts({"agent_worker:system_prompt": react_system_prompt})
        return agent

    @timing
    def get_bot_response(self, query, user_id, session_id, scheme_name, language):
        """
        Processes a user message with the router

        Parameters:
        query (str): User message to process
        session_id (str): Unique session id to keep track of agents

        Returns:
        str: The router response
        """
        logger.info(f"Processing query {query} for scheme name {scheme_name}.")
        try:
            time_start = datetime.now()
            today = time_start.strftime("%Y-%m-%d")
            api_log_filename = os.path.join(
                constants_utils.LOGGING_DATA_PATH, f"get_bot_response_{today}.json"
            )
            agent = self.get_agent(session_id, scheme_name)
            response = agent.chat(query)
            if "\nIntent: " in response.response:
                response, query_intent = response.response.split("\nIntent: ")
            else:
                response, query_intent = response.response, "convo_progress"
            if response not in all_responses:
                logger.info("Valid response not found, default response is being sent.")
                response, query_intent = constants_utils.DEFAULT_RESPONSE, "Invalid"
            memory = self.limit_router_history(agent)
            self.update_memory(session_id, memory)
        except Exception as e:
            logger.info(f"Encountered error {e}")
            response, query_intent = constants_utils.DEFAULT_RESPONSE, "Invalid"

        response_time = (datetime.now() - time_start).total_seconds() * 1000
        # Prepare the JSON line for logging query, it's intent, and response
        query_intent_response_json = {
            "user_id": user_id,
            "session_id": session_id,
            "query": query,
            "query_intent": query_intent,
            "language": language,
            "response": response,
            "response_time": round(response_time),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%s"),
            "scheme_name": scheme_name,
        }
        with open(api_log_filename, "a") as outfile:
            json.dump(query_intent_response_json, outfile)
            outfile.write("\n")

        # Translate English response to the Indic language
        if language != "English":
            query_intent_response_json["response"] = self.get_indic_google_translate(
                text=response, source_language="English", target_language=language
            )

        logger.info(f"Response: {query_intent_response_json['response']}")
        return query_intent_response_json

    def limit_router_history(self, agent):
        """
        Edits the agent history to limit the context of chat
        Parameters:
        agent (ReActAgent): Agent to edit the history of

        Returns:
        dict: Chat history dictionary
        """
        chat_history = agent.memory.chat_store.store["chat_history"]
        if chat_history is not None:
            user_indices = [i for i, x in enumerate(chat_history) if x.role == "user"]
            if (
                len(user_indices) >= constants_utils.ROUTER_MEMORY_LIMIT
            ):  # Check if the number of user messages is greater than limit
                index_to_slice = user_indices[-constants_utils.ROUTER_MEMORY_LIMIT]
                chat_history = chat_history[index_to_slice:]
            agent.memory.set(chat_history)
        return agent.memory.to_json()

    def clear_router_history(self, session_id):
        """
        Clears the session id so it can be reused

        Parameters:
        session_id (str): Unique session id to keep track of agents
        """
        logger.info(f"Clearing router history for session_id : {session_id}")
        if session_id in self.agent_memory_dict:
            del self.agent_memory_dict[session_id]
