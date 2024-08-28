import os
import random

# Root directory
root_dir = os.getcwd()

######## Dataset directory locations ########
# PM-Kisan dataset base data directory
data_dir = "/home/users/chintan/data/PM-Kisan/"
audio_response_output_filepath = os.path.join(root_dir, "audio_responses")
if not os.path.exists(audio_response_output_filepath):
    os.makedirs(audio_response_output_filepath)
logo_filepath = os.path.join(root_dir, "images", "PM_Kisan_Logo.png")
VALID_RESPONSES_DATA_PATH = "./data/json_data/"
CONVERSATIONAL_RESPONSES_DATA_PATH = "./data/json_data_convo/"
LOGGING_DATA_PATH = "./data/api_logs/"
PAGE_CONTENT_COLUMN = "question"
OUTPUT_PATH = "./vector_store/"
CONVO_STORE_OUTPUT_PATH = "./vector_store_convo/"
if not os.path.exists(OUTPUT_PATH):
    os.makedirs(OUTPUT_PATH)
if not os.path.exists(CONVO_STORE_OUTPUT_PATH):
    os.makedirs(CONVO_STORE_OUTPUT_PATH)
if not os.path.exists(LOGGING_DATA_PATH):
    os.makedirs(LOGGING_DATA_PATH)
LOAD_FROM_EXISTING_INDEX_STORE = True

RESPONSE_GENERATION_METHOD = (
    "vector_store"  # can be any of: [intent_detection, vector_store]
)

# Farmer Profile API params
FARMER_PROFILE_API_BASE_URL = (
    "https://exlink.pmkisan.gov.in/Services/chatbotservice.asmx/ChatbotUserDetails"
)
AUTHENTICATION_TYPES = [
    "Ben_Id",  # PM kisan registration id
    "Aadhar",  # 12 digit Aadhaar number
    "Mobile",  # PM kisan registration id
    "MobileAadhar",  # Mobile number + last 4 digits of Aadhaar number
]

# Golden dataset
# golden_dataset_filename = "Golden_records_grievances_Updated.xlsx"
golden_dataset_filename = "Golden_records_grievances_Updated_19th-June.xlsx"

# Grievance report dataset
grievance_report_filename = "05-31-2023-09:49:25::Grievance_Report.csv"

# user_id to fetch the dummy user profile from DB dataset
USER_ID = random.choice(
    [
        19877818,
        77536629,
        27918510,
        46572514,
        29123085,
        7939825,
        26119179,
        913112,
        7533641,
        19801917,
    ]
)
# Dummy session_id for internal demo app. Actual session_id gets passed when the official chatbot calls our API.
SESSION_ID = random.randint(1, 10000)


######## LLM Model #########
OPENAI_API_KEY = ""
LLM_VOICE_MODEL_NAME = "whisper-1"
LLM_QUERY_INTENT_DETECTION_MODEL_NAME = "facebook/bart-large-mnli"

# Vector store creation related constants
SIMILARITY_TOP_K = 10
SIMILARITY_SCORE_THRESHOLD = 0.85
EMBEDDING_MODEL = "thenlper/gte-large"  # can also use "openai", "intfloat/e5-large-v2"     # For the latest model, check: https://huggingface.co/spaces/mteb/leaderboard
TEXT_SPLITTER_CHUNK_SIZE = 1000
TEXT_SPLITTER_CHUNK_OVERLAP = 200
TEXT_SPLITTER_SEPARATOR = "\n\n"
CHATBOT_STREAMING_SLEEP_TIME = 0.01

ROUTER_VERBOSE = True
ROUTER_MEMORY_LIMIT = 3

VALID_SCHEME_INPUTS = [
    "General",
    "PM Kisan",
    "Kisan Credit Card",
    "PM Fasal Bima Yojana",
]
VALID_SCHEME_NAMES = VALID_SCHEME_INPUTS[1:]
SCHEME_NAME_OPTIONS = {
    "General": [],
    "PM Kisan": [
        "PM Kisan",
        "Kisan Samman Nidhi",
        "PM Kishaan",
        "PM Kisaan",
        "PM Kishan",
    ],
    "Kisan Credit Card": ["KCC", "Credit Scheme", "Credit Card"],
    "PM Fasal Bima Yojana": ["FBY", "Fasal Bima", "Bima scheme", "Bima Yojana"],
}

DEFAULT_RESPONSE = "Sorry, I was not able to understand your query. Please provide me with more details about it.\nI have information on the PM Kisan, Kisan Credit Card and PM Fasal Bima Yojana schemes. You can also click on the most frequently asked queries or scheme information, guidelines & commonly asked questions shown below."
WRONG_SCHEME_RESPONSE = "Sorry, it seems like you are asking a question on a different scheme ({found_scheme_name}) than what you have selected ({scheme_name}). Please select the correct scheme from the options above."
MULTIPLE_SCHEME_RESPONSE = "Sorry, it seems like you are asking a question on multiple schemes ({found_scheme_name}). Please ask a question for each scheme separately."

######## PM Kisan application level flags #########
# Greeting message on farmer login and launch of the chatbot
GREETING_MESSAGE = """
Dear <<Beneficiary Name>>, Welcome to the PM Kisan Grievance resolution system!

Pradhan Mantri Kisan Samman Nidhi (PM Kisan) is a scheme launched by the Government of India in the year 2019 to provide eligible farmers with Rs. 6000 as benefit by the central Government of India. The payment is done on quarterly basis with Rs. 2000 being deposited as direct benefit deposit mode to farmers bank account.

If you have a grievance related to the PM Kisan scheme, you can raise it by following the below steps:
1. Visit the official website of the PM Kisan Samman Nidhi at https://pmkisan.gov.in/.
2. Login to the portal with your credentials.
3. Enter your name, email ID, phone number, and select the category of your grievance (Payment issues, Profile correction, Surrender the benefit, etc.).
4. Describe your grievance in detail, attach any supporting documents if required, and submit your grievance.

If you are not satisfied, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606. The helpline is available on all working days from 9:30 AM to 6:00 PM.
"""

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
    ["Payment status not known"],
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
    ["Beneficiary marked as dead, deceased, or expired"],
    ["Marked as inactive"],
    # Land verification pending
    ["Land verification pending"],
    # Rejection
    ["Beneficiary rejected by bank or PFMS"],
    ["Registration rejected"],
]


# Frequently Asked Questions about the PM Kisan scheme (General info & guidelines)
FAQs = [
    # FAQs
    ["What is Pradhan Mantri Kisan Samman Nidhi (PM Kisan)?"],
    ["What are the benefits of the scheme?"],
    ["What are eligibility criteria for the PM Kisan scheme?"],
    ["What are the exclusion criteria?"],
    ["Who are eligible to get benefits under the scheme?"],
    ["Who are not eligible to get benefits under the scheme?"],
    [
        "What is the cut-off date for determination of eligibility of beneficiaries under the scheme?"
    ],
    ["What is the procedure of release of installments to the beneficiaries?"],
    [
        "What is the mandatory information required to be submitted on PM Kisan portal for the transfer of benefits?"
    ],
    [
        "How the beneficiaries under the scheme will be identified and shortlisted for payment of intended benefit?"
    ],
    ["How many times the benefit will be given in a year?"],
    ["How can farmers file grievances in PM Kisan?"],
    ["How can I register for PM Kisan online?"],
    ["How can I self-register through the PM Kisan mobile app?"],
    ["What documents are required for self-registration in PM Kisan?"],
    [
        "What will happen if the beneficiary gives incorrect declaration for the implementation of the scheme?"
    ],
    ["How long does it take for self-registration to be approved?"],
    ["Why is e-KYC required in PM Kisan?"],
    ["How to do e-KYC through PM Kisan mobile app?"],
    ["How to link aadhaar with a bank account?"],
    ["Whether it is compulsory for beneficiaries to give their bank account details?"],
    ["What is a bank account aadhaar seeding?"],
    [
        "Whether giving aadhaar details is mandatory for availing benefit under the scheme?"
    ],
    ["How to check PM Kisan beneficiary status?"],
    ["How to check if my name is included in the list of beneficiaries?"],
    [
        "How does a landholder farmers' family know that his / her name is included in the list of beneficiaries?"
    ],
    [
        "What is the remedy available for eligible beneficiary if his / her name is not included in the list of beneficiaries?"
    ],
    ["What is land seeding in PM Kisan?"],
    ["How can land details seeding be done in PM Kisan?"],
    ["What is the definition of 'family' under the scheme?"],
    ["Can farmers re-join the PM Kisan scheme after surrendering their benefits?"],
    [
        "What is the cut-off date for 'minor' children becoming 'major' under the scheme?"
    ],
    [
        "If a farmer registered under the scheme does not receive any installment in any 4 monthly period for any reason, whether he / she will be able to receive the same later on?"
    ],
    ["Can farmers connect with PM Kisan through social media?"],
]


# Language Translation constants
DEFAULT_LANGUAGE_TRANSLATION_LIBRARY = "GoogleTrans"  # ["IndicTrans2", "GoogleTrans"]
INDICTRANS2_API_ENDPOINT = (
    "https://indictrans2-test.apps.llm.wadhwaniai.org/api/predict"
)
DEFAULT_QUERY_INPUT_LANGUAGE = "English"
# Supported Indian laguages for translating the English text to Indian language
# NOTE: Add mappings here to add the support for any other Indic language
# List of supported languages: https://py-googletrans.readthedocs.io/en/latest/#googletrans-languages; https://cloud.google.com/translate/docs/languages
# NOTE: "not supported by GoogleTrans" commented languages are not supported by GoogleTrans open-source library that we're using. Language codes used against GoogleTrans key is dummy.
GOOGLETRANS_SUPPORTED_INDIC_LANGUAGES = [
    "English",
    "Hindi",
    "Gujarati",
    "Kannada",
    "Marathi",
    "Panjabi",
    "Bengali",
    "Odia (Oriya)",
    "Telugu",
    "Tamil",
    "Malayalam",
    "Sindhi (Devanagari)",
    "Nepali",
]
INDIC_LANGUAGES = {
    "English": {"IndicTrans2": "eng_Latn", "GoogleTrans": "en"},
    "Hindi": {"IndicTrans2": "hin_Deva", "GoogleTrans": "hi"},
    "Gujarati": {"IndicTrans2": "guj_Gujr", "GoogleTrans": "gu"},
    "Kannada": {"IndicTrans2": "kan_Knda", "GoogleTrans": "kn"},
    "Marathi": {"IndicTrans2": "mar_Deva", "GoogleTrans": "mr"},
    "Panjabi": {"IndicTrans2": "pan_Guru", "GoogleTrans": "pa"},
    "Bengali": {"IndicTrans2": "ben_Beng", "GoogleTrans": "bn"},
    "Odia (Oriya)": {"IndicTrans2": "ory_Orya", "GoogleTrans": "or"},
    "Telugu": {"IndicTrans2": "tel_Telu", "GoogleTrans": "te"},
    "Tamil": {"IndicTrans2": "tam_Taml", "GoogleTrans": "ta"},
    "Malayalam": {"IndicTrans2": "mal_Mlym", "GoogleTrans": "ml"},
    "Sindhi (Devanagari)": {"IndicTrans2": "snd_Deva", "GoogleTrans": "sd"},
    "Nepali": {"IndicTrans2": "npi_Deva", "GoogleTrans": "ne"},
    "Sanskrit": {
        "IndicTrans2": "san_Deva",
        "GoogleTrans": "sa",
    },  # not supported by GoogleTrans but supported by Google Translate API
    "Bhojpuri": {
        "IndicTrans2": "bhoj_Bhoj",
        "GoogleTrans": "bho",
    },  # not supported by GoogleTrans but supported by Google Translate API & IndicTrans2
    "Assamese": {
        "IndicTrans2": "asm_Beng",
        "GoogleTrans": "as",
    },  # not supported by GoogleTrans but supported by Google Translate API
    "Dogri": {
        "IndicTrans2": "doi_Deva",
        "GoogleTrans": "doi",
    },  # not supported by GoogleTrans but supported by Google Translate API
    "Konkani": {
        "IndicTrans2": "gom_Deva",
        "GoogleTrans": "gom",
    },  # not supported by GoogleTrans but supported by Google Translate API
    "Manipuri (Meitei)": {
        "IndicTrans2": "mni_Mtei",
        "GoogleTrans": "mni-Mtei",
    },  # not supported by GoogleTrans but supported by Google Translate API
    "Mizo": {
        "IndicTrans2": "miz_Mizo",
        "GoogleTrans": "lus",
    },  # not supported by GoogleTrans but supported by Google Translate API & IndicTrans2
    "Maithili": {
        "IndicTrans2": "mai_Deva",
        "GoogleTrans": "mai",
    },  # not supported by GoogleTrans but supported by Google Translate API
    "Kashmiri (Arabic)": {
        "IndicTrans2": "kas_Arab",
        "GoogleTrans": "ar",
    },  # not supported by GoogleTrans
    "Kashmiri (Devanagari)": {
        "IndicTrans2": "kas_Deva",
        "GoogleTrans": "kd",
    },  # not supported by GoogleTrans
    "Manipuri (Bengali)": {
        "IndicTrans2": "mni_Beng",
        "GoogleTrans": "mb",
    },  # not supported by GoogleTrans
    "Sindhi (Arabic)": {
        "IndicTrans2": "snd_Arab",
        "GoogleTrans": "sar",
    },  # not supported by GoogleTrans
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
