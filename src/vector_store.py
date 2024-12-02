import glob
import os
import shutil
import sys
import warnings
from pathlib import Path

import pandas as pd
from langchain.docstore.document import Document
from langchain_community.document_loaders import DataFrameLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

sys.path.append(str(Path(__file__).resolve().parent.parent))

import src.constants as constants_utils  # noqa: E402
from src.logger_utils import logger  # noqa: E402

logger = logger.getLogger(__name__)

warnings.filterwarnings("ignore")


class VECTOR_STORE_UTILS:
    def __init__(
        self,
        load_from_existing_index_store=constants_utils.LOAD_FROM_EXISTING_INDEX_STORE,
    ):
        self.load_from_existing_index_store = load_from_existing_index_store
        self.scheme_index = None
        self.convo_index = None
        self.complete_index = None
        self.embeddings = HuggingFaceEmbeddings(
            model_name=constants_utils.EMBEDDING_MODEL
        )

    def load_create_index(self):
        logger.info("Loading/Creating index")

        # Load index if self.load_from_existing_index_store == True
        if self.load_from_existing_index_store:
            if constants_utils.USE_LLM:
                self.scheme_index = self.load_index(
                    output_path=constants_utils.OUTPUT_PATH
                )
                self.convo_index = self.load_index(
                    output_path=constants_utils.CONVO_STORE_OUTPUT_PATH
                )
            else:
                self.complete_index = self.load_index(
                    output_path=constants_utils.OUTPUT_PATH
                )

        # For any reason, if index is not loaded then create the new index/vector store
        if constants_utils.USE_LLM:
            if not self.scheme_index:
                logger.info("Creating a new scheme Vector/Index store")
                self.scheme_index = self.create_index(
                    output_path=constants_utils.OUTPUT_PATH,
                    doc_filepaths=[constants_utils.VALID_RESPONSES_DATA_PATH],
                )
                logger.info("New scheme Vector/Index store created successfully!")

            if not self.convo_index:
                logger.info("Creating a new conversation Vector/Index store")
                self.convo_index = self.create_index(
                    output_path=constants_utils.CONVO_STORE_OUTPUT_PATH,
                    doc_filepaths=[constants_utils.CONVERSATIONAL_RESPONSES_DATA_PATH],
                )
                logger.info("New conversation Vector/Index store created successfully!")
        else:
            if not self.complete_index:
                logger.info("Creating a new complete Vector/Index store")
                self.complete_index = self.create_index(
                    output_path=constants_utils.OUTPUT_PATH,
                    doc_filepaths=[
                        constants_utils.VALID_RESPONSES_DATA_PATH,
                        constants_utils.CONVERSATIONAL_RESPONSES_DATA_PATH,
                    ],
                )
                logger.info("New complete Vector/Index store created successfully!")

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

    def load_documents(
        self,
        doc_filepath=constants_utils.VALID_RESPONSES_DATA_PATH,
        filter_on_scheme=True,
        verbose=False,
    ):
        """
        Load data in Document format from either doc_filepath.

        Args:
            doc_filepath: can be a directory or a filepath
        """
        if verbose:
            logger.info("Loading data into LangChain Documents format")
        documents = []
        file_list = glob.glob(os.path.join(doc_filepath, "*.json"))
        for file in file_list:
            if verbose:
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
                    if doc.metadata["scheme_name"]
                    in constants_utils.VALID_SCHEME_INPUTS
                ]
                documents.extend(filtered_documents)
            else:
                documents.extend(loader.load())

        logger.info("Data into Documents format loaded successfully!")
        return documents

    def create_index(
        self,
        output_path=constants_utils.OUTPUT_PATH,
        doc_filepaths=[constants_utils.VALID_RESPONSES_DATA_PATH],
    ):
        logger.info("Creating and storing index")

        # Delete the old index file
        shutil.rmtree(output_path, ignore_errors=True)
        logger.info(f"{output_path} deleted.")

        # Load data in Documents format that can be consumed for index creation
        documents = []
        for doc_filepath in doc_filepaths:
            documents.extend(self.load_documents(doc_filepath=doc_filepath))

        # Create the index from documents for search/retrieval
        index = None
        if documents:
            index = FAISS.from_documents(documents, self.embeddings)
            logger.info(f"Index created successfully! Saving index to: {output_path}")
            index.save_local(output_path)
            logger.info(f"Index created and stored at: {output_path} successfully!")
        else:
            logger.info("Empty documents. Index cannot neither be created nor saved!")
        return index

    def query(
        self,
        query,
        scheme_name,
        similarity_top_k=constants_utils.SIMILARITY_TOP_K,
    ):
        found_scheme_name = self.detect_scheme_name(query)
        logger.info(
            f"Running similarity search on '{query}' with scheme name {scheme_name} and detected scheme name {found_scheme_name}"
        )
        if constants_utils.USE_LLM:
            index = self.scheme_index
        else:
            index = self.complete_index
        if (
            found_scheme_name == []
            and scheme_name not in constants_utils.VALID_SCHEME_NAMES
        ):
            similar_queries = index.similarity_search_with_relevance_scores(
                query, k=similarity_top_k
            )
            similar_queries = self.filter_queries(
                similar_queries, scheme_name
            )  # Handles wrong scheme name situation
            return similar_queries[0]
        elif len(found_scheme_name) == 1:
            if scheme_name not in found_scheme_name and scheme_name in constants_utils.VALID_SCHEME_NAMES:
                response = constants_utils.WRONG_SCHEME_RESPONSE.format(
                    found_scheme_name=found_scheme_name[0], scheme_name=scheme_name
                )
                response_document = Document(
                    page_content="",
                    metadata={"response": response, "query_intent": "Invalid"},
                )
                return [response_document, 100]
            else:
                similar_queries = index.similarity_search_with_relevance_scores(
                    query, k=similarity_top_k
                )
                similar_queries = self.filter_queries(
                    similar_queries, found_scheme_name[0]
                )
                return similar_queries[0]
        elif len(found_scheme_name) > 1:
            similar_queries = index.similarity_search_with_relevance_scores(query, k=1)
            if (
                similar_queries[0][1]
                > constants_utils.SIMILARITY_SCORE_THRESHOLD_MULTI_SCHEME
            ):
                logger.info(
                    f"Found multiple schemes {found_scheme_name}, returning a confident response"
                )
                return similar_queries[0]
            else:
                response = constants_utils.MULTIPLE_SCHEME_RESPONSE.format(
                    found_scheme_name=", ".join(found_scheme_name),
                )
                response_document = Document(
                    page_content="",
                    metadata={"response": response, "query_intent": "Invalid"},
                )
                return [response_document, 100]

    def detect_scheme_name(self, query):
        processed_query = "".join([i.lower() for i in query if i.isalnum()])
        found_scheme_name = []
        for scheme_name_choice in constants_utils.VALID_SCHEME_NAMES:
            for option in constants_utils.SCHEME_NAME_OPTIONS[scheme_name_choice]:
                processed_option = "".join([i.lower() for i in option if i.isalnum()])
                if processed_option in processed_query:
                    found_scheme_name.append(scheme_name_choice)
        found_scheme_name = list(set(found_scheme_name))
        found_scheme_name.sort()
        return found_scheme_name

    def query_conversation(self, query):
        return self.convo_index.similarity_search_with_relevance_scores(query, k=1)[0]

    def filter_queries(self, queries, scheme_name):
        filtered_queries = queries
        if scheme_name in constants_utils.VALID_SCHEME_NAMES:
            filtered_queries = [
                query
                for query in queries
                if query[0].metadata["scheme_name"] == scheme_name
                or query[0].metadata["scheme_name"] == "General"
            ]
        if filtered_queries == []:
            filtered_queries = [[None, 0]]
        return filtered_queries
