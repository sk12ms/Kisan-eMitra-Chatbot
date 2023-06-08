"""
Install below requirements:
    pip install faiss-cpu
    pip install xformers
    pip install einops
    pip install sentence-transformers==2.2.2
    pip install transformers
    pip install llama-index==0.6.0.alpha3
    pip install langchain
    pip install deepspeed
    pip install accelerate
    pip install sentencepiece
    pip install bitsandbytes
    pip install torch==2.0.0
"""


from langchain import HuggingFacePipeline
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from langchain import PromptTemplate, LLMChain


model_name = "tiiuae/falcon-7b-instruct"

tokenizer = AutoTokenizer.from_pretrained(model_name)

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    device_map="auto",
)

pipeline = pipeline(
    "text-generation", # task
    model=model,
    tokenizer=tokenizer,
    # load_in_4bit=True,
    max_length=1024,
    max_new_tokens=1024,
    do_sample=True,
    top_k=10,
    num_return_sequences=1,
    eos_token_id=tokenizer.eos_token_id
)

llm = HuggingFacePipeline(pipeline=pipeline, model_kwargs={'temperature': 0})


######### Create Vector Store #########
from langchain.text_splitter import CharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS

# Load data from PDF
from langchain.document_loaders import PyPDFLoader
filepath = 'https://niphm.gov.in/IPMPackages/Wheat.pdf'
loader = PyPDFLoader(filepath)
documents = loader.load_and_split()

text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=0)
documents = text_splitter.split_documents(documents)

# Use open-source Embeddings from HF
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

# Find similar docs that are relevant to the question
docsearch = FAISS.from_documents(documents, embeddings)

question = "What are the dos and don'ts in IPM for Wheat?"

# Search for the similar docs
docs = docsearch.similarity_search(question, k=2)


######### Prompting to LLM for QA #########
prompt_template = """You are a helpful AI assistant. Use the following pieces of context to answer the question comprehensively at the end. Start the answer by giving short summary and write the answer starting with Here are some of the key points:. Write each sentence separately with numbering. If you don't know the answer, just say that you don't know, don't try to make up an answer. If the question is not related to the context, politely respond that you are tuned to only answer questions that are related to the context.

    {context}

    Question: {question}

    Answer in English:
"""

from langchain.prompts import PromptTemplate
from langchain.chains.question_answering import load_qa_chain
prompt = PromptTemplate(template=prompt_template, input_variables=["context", "question"])
qa_chain = load_qa_chain(llm=llm, chain_type='stuff', prompt=prompt)
import pdb; pdb.set_trace()
out_dict = qa_chain({"input_documents": docs, "question": question}, return_only_outputs=True)
print(out_dict['output_text'])
