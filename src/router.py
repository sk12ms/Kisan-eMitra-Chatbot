import warnings
from functools import partial

from llama_index.core.agent import ReActAgent
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.tools import FunctionTool
from llama_index.llms.ollama import Ollama

import src.constants as constants_utils
from src.logger_utils import logger
from src.pm_kisan import PM_KISAN
from src.prompts import react_system_prompt

warnings.filterwarnings("ignore")

pm_kisan_obj = PM_KISAN()


class Router:
    def __init__(self, answer_func, invalid_func):
        self.tools = {}
        for scheme_name in constants_utils.VALID_SCHEME_INPUTS:
            scheme_name_fn = partial(answer_func, scheme_name=scheme_name)
            scheme_name_fn.__name__ = "answer"
            self.tools[scheme_name] = [
                FunctionTool.from_defaults(fn=scheme_name_fn, return_direct=True),
                FunctionTool.from_defaults(fn=invalid_func, return_direct=True),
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
            llm=Ollama(model="ajindal/llama3.1-storm:8b", request_timeout=60),
            tools=self.tools[scheme_name],
            verbose=constants_utils.ROUTER_VERBOSE,
            chat_history=chat_history,
            system_prompt=react_system_prompt,
        )
        agent.update_prompts({"agent_worker:system_prompt": react_system_prompt})
        return agent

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
