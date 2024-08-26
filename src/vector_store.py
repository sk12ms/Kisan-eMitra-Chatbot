import glob
import os
import shutil
import sys
import warnings
from pathlib import Path

import pandas as pd
from langchain.docstore.document import Document
from langchain_community.document_loaders import DataFrameLoader
from langchain_community.embeddings import HuggingFaceEmbeddings, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

sys.path.append(str(Path(__file__).resolve().parent.parent))

import src.constants as constants_utils  # noqa: E402
from src.logger_utils import logger  # noqa: E402

logger = logger.getLogger(__name__)


openai_api_key = constants_utils.OPENAI_API_KEY

warnings.filterwarnings("ignore")


class VECTOR_STORE_UTILS:
    def __init__(
        self,
        load_from_existing_index_store=constants_utils.LOAD_FROM_EXISTING_INDEX_STORE,
    ):
        self.load_from_existing_index_store = load_from_existing_index_store

        self.index = None
        self.convo_index = None
        self.embeddings = None

        # Load Embeddings for RAG-QA task
        self.load_embeddings(model_name=constants_utils.EMBEDDING_MODEL)

    def load_embeddings(self, model_name):
        if model_name == "openai":
            # Initialize embeddings (we can also use other embeddings)
            self.embeddings = OpenAIEmbeddings(openai_api_key=openai_api_key)
        # Open-source model
        else:
            # Using the top open-source Embedding model from the HF leaderboard (https://huggingface.co/spaces/mteb/leaderboard)
            # NOTE: We've also tried a few other embedding models: all-MiniLM-L6-v2, all-mpnet-base-v2. But e5-large-v2 found to be perform better.
            self.embeddings = HuggingFaceEmbeddings(model_name=model_name)

    def load_create_index(self):
        logger.info("Loading/Creating index")

        # Load index if self.load_from_existing_index_store == True
        if self.load_from_existing_index_store:
            self.index = self.load_index(output_path=constants_utils.OUTPUT_PATH)
            self.convo_index = self.load_index(
                output_path=constants_utils.CONVO_STORE_OUTPUT_PATH
            )

        # For any reason, if index is not loaded then create the new index/vector store
        if not self.index:
            logger.info("Creating a new Vector/Index store")
            self.index = self.create_store_index(
                output_path=constants_utils.OUTPUT_PATH,
                doc_filepath=constants_utils.VALID_RESPONSES_DATA_PATH,
            )
            logger.info("New Vector/Index store created successfully!")

        if not self.convo_index:
            logger.info("Creating a new conversation Vector/Index store")
            self.convo_index = self.create_store_index(
                output_path=constants_utils.CONVO_STORE_OUTPUT_PATH,
                doc_filepath=constants_utils.CONVERSATIONAL_RESPONSES_DATA_PATH,
            )
            logger.info("New conversation Vector/Index store created successfully!")

    def create_index(self, documents):
        logger.info("Creating index...")

        if not documents:
            logger.warning("Empty documents. Index cannot be created!")
            return None

        # Vector store using Facebook AI Similarity Search
        index = FAISS.from_documents(documents, self.embeddings)

        logger.info("Index created successfully!")
        return index

    def load_index(self, output_path=constants_utils.OUTPUT_PATH):
        logger.info(f"Loading index from: {output_path}")

        if not os.path.exists(output_path):
            logger.warning(
                f"Cannot load index from {output_path} as the path doest not exist!"
            )
            index = None
        else:
            try:
                index = FAISS.load_local(
                    output_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True,
                )
                logger.info(f"Index loaded from: {output_path} successfully!")
            except Exception as e:
                logger.error(f"Cannot load index from {output_path}: {e}")
                index = None
                pass
        return index

    def store_index(self, index, output_path=constants_utils.OUTPUT_PATH):
        if not index:
            logger.warning(f"Cannot write an empty index to: {output_path}!")
            return

        logger.info(f"Saving index to: {output_path}")

        if not os.path.exists(output_path):
            os.makedirs(output_path)

        index.save_local(output_path)
        logger.info(f"Index saved to: {output_path} successfully!")

    def load_documents(
        self,
        doc_filepath=constants_utils.VALID_RESPONSES_DATA_PATH,
        filter_on_scheme=True,
    ):
        """
        Load data in Document format from either doc_filepath.

        Args:
            doc_filepath: can be a directory or a filepath
        """
        logger.info("Loading data into LangChain Documents format")
        documents = []
        file_list = glob.glob(os.path.join(doc_filepath, "*.json"))
        for file in file_list:
            logger.info(f"Loading data from {file}")
            # Load JSON into pandas df
            df = pd.read_json(
                file
            )  # pass lines=True if JSON file contains record per line
            # Dump df to JSON file with indentation - not line per record
            # df.to_json('surrender.json', orient='records', indent=4)
            loader = DataFrameLoader(
                df, page_content_column=constants_utils.PAGE_CONTENT_COLUMN
            )
            # Load data from PDFs stored in local directory
            if filter_on_scheme:
                filtered_documents = [
                    doc
                    for doc in loader.load()
                    if doc.metadata["scheme_name"] in constants_utils.VALID_SCHEME_NAMES
                ]
                documents.extend(filtered_documents)
            else:
                documents.extend(loader.load())

        logger.info("Data into Documents format loaded successfully!")
        return documents

    def create_store_index(
        self,
        output_path=constants_utils.OUTPUT_PATH,
        doc_filepath=constants_utils.VALID_RESPONSES_DATA_PATH,
    ):
        logger.info("Creating and storing index")

        # Delete the old index file
        shutil.rmtree(output_path, ignore_errors=True)
        logger.info(f"{output_path} deleted.")

        # Load data in Documents format that can be consumed for index creation
        documents = self.load_documents(doc_filepath=doc_filepath)

        # Create the index from documents for search/retrieval
        index = self.create_index(documents=documents)

        # Store index
        self.store_index(index=index, output_path=output_path)

        logger.info("Index created and stored successfully!")
        return index

    def query(
        self,
        query,
        scheme_name,
        similarity_top_k=constants_utils.SIMILARITY_TOP_K,
    ):
        if scheme_name in constants_utils.VALID_SCHEME_NAMES:
            if constants_utils.SCHEME_NAME_DETECTION:
                found_scheme_name = self.detect_scheme_name(query, scheme_name)
                if found_scheme_name != scheme_name:
                    response = constants_utils.WRONG_SCHEME_RESPONSE.format(
                        found_scheme_name=found_scheme_name, scheme_name=scheme_name
                    )
                    response_document = Document(
                        page_content="",
                        metadata={"response": response, "query_intent": "Invalid"},
                    )
                    return [response_document, 100]

            # If scheme name detection is off or scheme name is correct
            similar_queries = self.index.similarity_search_with_relevance_scores(
                query, k=similarity_top_k
            )
            filtered_similar_queries = [
                similar_query
                for similar_query in similar_queries
                if similar_query[0].metadata["scheme_name"] == scheme_name
            ]
            if not filtered_similar_queries:
                filtered_similar_queries = [[None, 0]]
            return filtered_similar_queries[0]
        else:
            return self.index.similarity_search_with_relevance_scores(query, k=1)[0]

    def detect_scheme_name(self, query, scheme_name):
        found_scheme_name = scheme_name
        for scheme_name_choice in constants_utils.VALID_SCHEME_NAMES:
            for option in constants_utils.SCHEME_NAME_OPTIONS[scheme_name_choice]:
                processed_query = "".join([i.lower() for i in query if i.isalpha()])
                processed_option = "".join([i.lower() for i in option if i.isalpha()])
                if processed_option in processed_query:
                    found_scheme_name = scheme_name_choice
        return found_scheme_name

    def query_conversation(self, query):
        return self.convo_index.similarity_search_with_relevance_scores(query, k=1)[0]
