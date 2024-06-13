import os
import shutil
import pandas as pd
import glob
import warnings

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
import src.constants as constants_utils
from src.logger_utils import logger
logger = logger.getLogger(__name__)

from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.document_loaders import DataFrameLoader

openai_api_key = constants_utils.OPENAI_API_KEY

warnings.filterwarnings("ignore")


class VECTOR_STORE_UTILS:
    def __init__(
        self,
        load_from_existing_index_store=constants_utils.LOAD_FROM_EXISTING_INDEX_STORE
    ):
        self.load_from_existing_index_store = load_from_existing_index_store

        self.index = None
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
            self.index = self.load_index()

        # For any reason, if index is not loaded then create the new index/vector store
        if not self.index:
            logger.info(f"Creating a new Vector/Index store")

            # Build the Vector/Index store
            self.index = self.create_store_index()

            logger.info(
                f"New Vector/Index store created successfully!"
            )


    def create_index(self, documents):
        logger.info("Creating index...")
        
        if not documents:
            logger.warning("Empty documents. Index cannot be created!")
            return None

        # Vector store using Facebook AI Similarity Search
        index = FAISS.from_documents(documents, self.embeddings)

        logger.info("Index created successfully!")
        return index
    

    def load_index(self):
        logger.info(f"Loading index from: {constants_utils.OUTPUT_PATH}")
        
        if not os.path.exists(constants_utils.OUTPUT_PATH):
            logger.warning(
                f"Cannot load index from {constants_utils.OUTPUT_PATH} as the path doest not exist!"
            )
            index = None
        else:
            try:
                index = FAISS.load_local(constants_utils.OUTPUT_PATH, self.embeddings)
                logger.info(f"Index loaded from: {constants_utils.OUTPUT_PATH} successfully!")
            except Exception as e:
                logger.error(f"Cannot load index from {constants_utils.OUTPUT_PATH}: {e}")
                index = None
                pass
        return index
    

    def store_index(self, index):
        if not index:
            logger.warning(f"Cannot write an empty index to: {constants_utils.OUTPUT_PATH}!")
            return

        logger.info(f"Saving index to: {constants_utils.OUTPUT_PATH}")

        if not os.path.exists(constants_utils.OUTPUT_PATH) and os.path.isdir(constants_utils.OUTPUT_PATH):
            os.makedirs(constants_utils.OUTPUT_PATH)
        
        index.save_local(constants_utils.OUTPUT_PATH)
        logger.info(f"Index saved to: {constants_utils.OUTPUT_PATH} successfully!")
    

    def load_documents(self, documents):
        """
        Load data in Document format from either doc_filepath.

        Args:
            doc_filepath: can be a directory or a filepath
        """
        logger.info(f"Loading data into LangChain Documents format")

        doc_filepath = constants_utils.DATA_PATH
        file_list = glob.glob(os.path.join(doc_filepath, '*.json'))

        for file in file_list:
            logger.info(f"Loading data from {file}")
            # Load JSON into pandas df
            df = pd.read_json(file)     # pass lines=True if JSON file contains record per line
            # Dump df to JSON file with indentation - not line per record
            # df.to_json('surrender.json', orient='records', indent=4)
            loader = DataFrameLoader(df, page_content_column=constants_utils.PAGE_CONTENT_COLUMN)
            # Load data from PDFs stored in local directory
            documents.extend(loader.load())

        logger.info(f"Data into Documents format loaded successfully!")

    
    def create_store_index(
        self
    ):
        logger.info(f"Creating and storing index")

        # Delete the old index file
        shutil.rmtree(constants_utils.OUTPUT_PATH, ignore_errors=True)
        logger.info(f"{constants_utils.OUTPUT_PATH} deleted.")

        # Load data in Documents format that can be consumed for index creation
        documents = []
        self.load_documents(documents=documents)

        # Create the index from documents for search/retrieval
        index = self.create_index(
            documents=documents
        )

        # Store index
        self.store_index(index=index)

        logger.info(f"Index created and stored successfully!")
        return index
    

    def query(
        self,
        query,
        scheme_name,
        similarity_top_k=constants_utils.SIMILARITY_TOP_K,
    ):
        print("HERE\n\n\n")
        similar_queries = self.index.similarity_search_with_relevance_scores(query, k=similarity_top_k)
        chosen_similar_query = [constants_utils.DEFAULT_RESPONSE, 0]
        for similar_query, score in similar_queries:
            if similar_query.metadata["scheme_name"] == scheme_name:
                print(similar_query, score)
                chosen_similar_query = [similar_query, score]
                break
        print("Selected", chosen_similar_query)
        print()
        import pdb
        pdb.set_trace()
        return chosen_similar_query
