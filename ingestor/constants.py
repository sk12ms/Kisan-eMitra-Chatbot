KNOWLEDGE_BASE_PATH = "../data/json_data"

LOG_FILE_PATH = "./logs.txt"

LOGO_FILE_PATH = "../images/PM_Kisan_Logo.png"

LLM_MODEL_NAME = "gpt-3.5-turbo-0125"
LLM_MODEL_PROMPT_COST = 0.0005
LLM_MODEL_COMPLETION_COST = 0.0015
LLM_RESPONSE_MAX_TOKENS = 2048

PROMPTS = {
    "QUESTION GENERATION": """You are an Indian government policy expert for farmers. Given the user input, generate a list of questions that ask the same question in different ways. Do not generate anything that would have a different answer than the user input. Generate at most {num} questions. Do not output anything but a numbered list of questions.\nUser Input: ```{inspiration}```\nOutput: """,
    "SPELLING MISTAKE GENERATION": """You are an Indian government policy expert for farmers. Given the user input, generate a list of questions that ask the same question but with minor spelling mistakes. Do not generate any different question than the user input. Generate at most {num} questions. Do not output anything but a numbered list of questions.\nUser Input: ```{inspiration}```\nOutput: """,
    "HINGLISH GENERATION": """You are an Indian government policy expert for farmers. Given the user input, generate a list of questions that ask the same question but in different ways of Hindi + English (Hinglish). Do not generate any different question than the user input. Generate at most {num} questions. Do not output anything but a numbered list of questions.\nUser Input: ```{inspiration}```\nOutput: """,
}

RESPONSE_GENERATION_PROMPT = """You are an Indian government policy expert. Use the user question and the reference answer to output a conversational answer. If you don't have see a question, base your answer only on the reference answer. Start all your answers with 'Dear beneficiary' and follow it with a single new line character. If you feel the answer is very mechanical, make it slightly conversational but follow the same vocabulary as the reference and ensure everything mentioned in the reference is present in your answer. End the answer with something on the lines of 'Please let me know if you have more questions on ...'.\nQuestion: ```{q}```\nReference Answer: ```{a}```\nAnswer:"""

KB_GENERATION_PROMPT = """You are an expert question-and-answer creator, who can create diverse question-answer pairs from the user input delimited by triple quotes. Create a maximum number of questions possible from the given text. Do not create any composite questions, if there are any composite questions break them into multiple questions.

Perform the following steps to achieve this task:
Step 1: Start an empty list.

Step 2: Analyse all the text given to you and extract all the abbreviations, acronyms, and government schemes or programs present in the text. Create questions and answers explaining the abbreviations and acronyms present so that each of them is covered by a question. The answer should start with `Dear Beneficiary, ...` and be something a chatbot would answer. Append all the questions and answers you created to the list. The output format is `Question - question\nAnswer - answer\n\n`.

Step 3: Now create comprehensive question-and-answer pairs from that text, such that no information is left out or you can not create more questions out of that text.  The questions should be diverse and cover all the ways in which any information can be asked from the text. Append these questions and answers to the Python list we created.

Step 4: Take a look at the content again and add the questions you have missed in the previous steps. Append these questions and answers to the Python list we created.

Step 5: Now go through the list once again and create any follow-up questions that could be asked based on the answers and add the follow-up questions with their answers in your list. Append these questions and answers to the python list we created.

Step 6: After you are done creating all the possible questions and answers, edit . 
Do not show your reasoning or any intermediate steps, just provide the final list of questions in the required format"

User Input: ```{source}```
"""