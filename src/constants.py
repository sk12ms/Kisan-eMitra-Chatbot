import os

# Root directory
root_dir = os.getcwd()

######## Dataset directory locations ########
# PM-Kisan dataset base data directory
data_dir = "/home/users/chintan/data/PM-Kisan/"
audio_response_output_filepath = os.path.join(root_dir, "audio_responses")
if not os.path.exists(audio_response_output_filepath):
    os.makedirs(audio_response_output_filepath)
logo_filepath = os.path.join(root_dir, "images", "PM_Kisan_Logo.png")

# Golden dataset
# golden_dataset_filename = "Golden_records_grievances_Updated.xlsx"
golden_dataset_filename = "Golden_records_grievances_Updated_19th-June.xlsx"

# Grievance report dataset
grievance_report_filename = "05-31-2023-09:49:25::Grievance_Report.csv"


######## PM Kisan application level flags #########



######## LLM Model #########
LLM_GPT_MODEL_NAME = "gpt-3.5-turbo"
LLM_RESPONSE_MAX_TOKENS = 512
LLM_VOICE_MODEL_NAME = "whisper-1"
LLM_QUERY_INTENT_DETECTION_MODEL_NAME = "facebook/bart-large-mnli"
max_new_tokens = 250
temperature = 0.5
top_p = 0.9
do_sample = True
LAST_N_HISTORY = 5      # Last N query-response to store in the history per session
CHATBOT_STREAMING_SLEEP_TIME = 0.005

# Greeting message on farmer login and launch of the chatbot
GREETING_MESSAGE = """
Dear Beneficiary, Welcome to the PM Kisan Grievance resolution system!

Pradhan Mantri Kisan Samman Nidhi(PM KISAN) is a scheme launched by the government of India in the year 2019 to provide eligible farmers with Rs. 6000 as benefit by the central government of India. The payment is done on quarterly basis with Rs. 2000 being deposited as direct benefit deposit mode to farmers bank account.

If you have a grievance related to the PM Kisan scheme, you can raise it by following these steps:
1. Visit the official website of the PM KISAN SAMMAN NIDHI https://pmkisan.gov.in/.
2. Login to the portal with your credentials.
3. Enter your name, email ID, phone number, and select the category of your grievance (Payment issues, Profile correction, Surrender the benefit, etc.).
4. Describe your grievance in detail, attach any supporting documents if required, and submit your grievance.

If you are not satisfied, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.
"""

# Greeting message on the 1st query from farmer
GREETING_MESSAGE_AFTER_1st_QUERY = """
Dear Beneficiary, thank you for reaching out to us! In order to provide you with the correct resolution, we kindly request you to provide your Aadhaar number, PM Kisan ID or Mobile number.
"""

TEMPLATE = """
    Assistant is a large language model.

    Assistant is designed to be able to assist with a wide range of tasks, from answering simple questions to providing in-depth explanations and discussions on a wide range of topics. As a language model, Assistant is able to generate human-like text based on the input it receives, allowing it to engage in natural-sounding conversations and provide responses that are coherent and relevant to the topic at hand.

    Assistant is constantly learning and improving, and its capabilities are constantly evolving. It is able to process and understand large amounts of text, and can use this knowledge to provide accurate and informative responses to a wide range of questions. Additionally, Assistant is able to generate its own text based on the input it receives, allowing it to engage in discussions and provide explanations and descriptions on a wide range of topics.

    Overall, Assistant is a powerful tool that can help with a wide range of tasks and provide valuable insights and information on a wide range of topics. Whether you need help with a specific question or just want to have a conversation about a particular topic, Assistant is here to assist.

    Question: {human_input}
    Chatbot:"""


# Query intent types. We can have multiple class labels for a single query and handle it in the query intent detection.
QUERY_TYPES = {
    # Installment pending, not received, payment issues
    "Installment not received": "Installment not received",
    # "Payment status not known": "Payment status not known",
    "Payment credited to wrong bank account": "Payment credited to wrong bank account",
    "Bank account closed, blocked, or frozen": "Bank account closed, blocked, or frozen",
    "Bank account frozen": "Bank account closed, blocked, or frozen",
    "Bank account blocked": "Bank account closed, blocked, or frozen",
    "Bank account closed": "Bank account closed, blocked, or frozen",

    # Update KYC (Farmer profile correction)
    "Update name as per aadhar": "Name Correction Required",
    "Name correction": "Name Correction Required",
    "Wrong name": "Name Correction Required",
    "Incorrect name": "Name Correction Required",

    # DOB correction
    "Date of birth correction": "DOB Correction Required",
    "DOB correction": "DOB Correction Required",
    
    # e-KYC correction
    "e-KYC correction": "e-KYC Correction Required",
    "change or update ekyc": "e-KYC Correction Required",

    # Gender correction
    "Gender correction": "Gender Correction Required",
    "Gender not correct": "Gender Correction Required",
    "Gender wrong": "Gender Correction Required",
    "Change gender": "Gender Correction Required",
    "Update gender": "Gender Correction Required",

    # Mobile number correction
    "Mobile or contact number correction": "Mobile Correction Required",
    "Wrong mobile or contact number": "Mobile Correction Required",
    "Change or update mobile number": "Mobile Correction Required",
    "Change or update contact number": "Mobile Correction Required",
    "Mobile or contact number mistake": "Mobile Correction Required",

    # Bank account number correction
    "Account number is not correct": "Bank account Correction Required",
    "Bank account details correction": "Bank account Correction Required",

    # Bank account not linked with Aadhar
    "Bank account not linked with aadhaar": "Bank account not linked with aadhaar",
    "Bank account not enabled for DBT": "Bank account not enabled for DBT",
    "Beneficiary rejected by bank or PFMS": "Beneficiary rejected by PFMS or Bank",
    "Beneficiary rejected by bank": "Beneficiary rejected by PFMS or Bank",
    "Beneficiary rejected by PFMS": "Beneficiary rejected by PFMS or Bank",

    # Surrender
    "Surrender": "Surrender",
    "Don’t want benefit": "Surrender",
    "Give up benefit": "Surrender",
    "Close account": "Surrender",
    "Farmer dead, close account": "Account Holder Expired",
    "Beneficiary become dead": "Account Holder Expired",

    # Land verification pending
    "Land verification pending": "Land verification pending",

    # Rejection
    "Registration rejected": "Registration rejected",

    # Eligible / Ineligible
    "Marked as ineligible": "Marked as ineligible",
    # "Marked as dead": "Marked as dead",
    # "Marked as deceased": "Marked as dead",
    "Marked as inactive": "Marked as inactive",
    
    
    # Invalid/Junk queries
    "aaa": "Invalid",
    "abc": "Invalid",
    "123": "Invalid",

    # Greetings
    "Hi": "Greeting",
    "Hey": "Greeting",
    "Namaste": "Greeting",
    "Welcome": "Greeting",
    "How are you": "Greeting",
    "Good morning": "Greeting",
    "Good night": "Greeting",
    "Good Bye": "Greeting",
    "What do you do": "Greeting",
}


# Most frequently asked queries
MOST_FREQUENT_QUERIES = [
    # Payment issues
    ["Installment not received"],
    # ["Payment status not known"],
    ["PM Kisan benefit going in wrong bank account"],
    ["Bank account closed, blocked, or frozen"],
    
    # Surrender, Beneficiary dead
    ["Surrender PM Kisan benefit"],
    ["Farmer is dead, close the account"],

    # Farmer name correction
    ["Name correction as per aadhar"],
    ["e-KYC correction"],
    ["Date of birth correction"],

    # Gender correction
    ["Gender correction"],

    # Mobile number / KYC correction
    ["Mobile number correction"],

    # Bank account not linked with Aadhar
    ["Bank account not linked with aadhaar"],

    # Bank account correction
    ["Incorrect bank account number"],
    ["Bank account details correction"],

    # Eligible / Ineligible
    ["Wrongly marked as ineligible"],
    # ["Beneficiary marked as dead"],
    ["Marked as inactive"],

    # Land verification pending
    ["Land verification pending"],

    # Rejection
    ["Beneficiary rejected by bank or PFMS"],
    ["My registration rejected"],
]


DEFAULT_QUERY_INPUT_LANGUAGE = "English"
# Supported Indian laguages for translating the English text to Indian language
# NOTE: Add mappings here to add the support for any other Indic language
# List of supported languages: https://py-googletrans.readthedocs.io/en/latest/#googletrans-languages
INDIC_LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Gujarati": "gu",
    "Kannada": "kn",
    "Marathi": "mr",
    "Panjabi": "pa",
    "Bengali": "bn",
    "Odia": "or",
    "Telugu": "te",
    "Tamil": "ta",
    "Malayalam": "ml",
    "Nepali": "ne",
}

# Supported Indic languages for Text-to-Speech coversion
TEXT_TO_SPEECH_INDIC_LANGUAGES = {
    "English": "en-IN",
    "Hindi": "hi-IN",
}
TEXT_TO_SPEECH_AUDIO_PATH = os.path.join(root_dir, "audio_input")


# AWS / S3 flags
REGION_NAME = "ap-south-1"



######## Error Codes constants ########
ERROR_CODES = {
    "SUCCESS": [200, "The action was successful."],
    "INTERNAL_SERVER_ERROR": [
        500,
        "An unknown error occurred, please try again!",
    ],
    "BAD_REQUEST": [
        400,
        "The action seems to be invalid, please try again!",
    ],
    "SERVICE_UNAVAILABLE": [
        503,
        "Our system is facing an overload, please wait before trying again!",
    ],
    "EMPTY_QUERY_ERROR": [
        606,
        "Empty query. Please try again!",
    ],
    "CLEAR_HISTORY_ERROR": [
        607,
        "We encountered an error when clearing history, please try again!",
    ],
    "LANGUAGE_TRANSLATION_EMPTY_TEXT_ERROR": [
        611,
        "Empty text. Please provide the text that needs to be translated.",
    ],
}
