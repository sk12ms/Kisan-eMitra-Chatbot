import os

# Root directory
root_dir = os.getcwd()

######## Dataset directory locations ########
# PM-Kisan dataset base data directory
data_dir = "/home/users/chintan/data/PM-Kisan/"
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

USE_LLM = False
RESPONSE_GENERATION_METHOD = (
    "vector_store"  # can be any of: [intent_detection, vector_store]
)
CHATBOT_STREAMING_SLEEP_TIME=0.01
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

# Vector store creation related constants
SIMILARITY_TOP_K = 10
SIMILARITY_SCORE_THRESHOLD = 0.85
SIMILARITY_SCORE_THRESHOLD_MULTI_SCHEME = 0.95
EMBEDDING_MODEL = "thenlper/gte-large"  # can also use "openai", "intfloat/e5-large-v2"     # For the latest model, check: https://huggingface.co/spaces/mteb/leaderboard

ROUTER_VERBOSE = True
ROUTER_MEMORY_LIMIT = 5
MEMORY_SOURCE = "local"
CONCURRENT_USER_LIMIT = 100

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
        "Samman Nidhi",
        "PM Kishaan",
        "PM Kisaan",
        "PM Kissan",
        "Income support",
        "Farmer families",
        "6000",
        "Agriculture support",
        "Direct benefit transfer",
        "DBT",
        "Financial assistance",
        "Installment",
        "Instalment",
        "Ineligible",
        "eKYC",
        "Land Seeding",
        "Aadhaar seeded bank account",
        "Money",
        "Paisa",
        "Rupaya",
        "2000",
        "Every month",
    ],
    "Kisan Credit Card": [
        "KCC",
        "Credit Scheme",
        "Credit Card",
        "ATM",
        "Crop loan",
        "Interest",
        "Short-term credit",
        "Input purchase loan",
        "Post-harvest expenses",
        "Agricultural credit",
        "Investment credit",
        "Revolving cash credit",
        "Financing margin",
        "Repayment period",
        "Marketing expenses",
        "Dairy credit",
        "Animal Husbandry credit",
        "Fisheries credit",
        "Non-farm activities",
        "Poultry credit",
        "Collateral-free loan",
        "Prompt repayment incentive",
    ],
    "PM Fasal Bima Yojana": [
        "FBY",
        "Bima",
        "Insurance",
        "RWCBIS",
        "Restructured Weather Based Crop Insurance Scheme",
        "Insurance",
        "Crop damage",
        "Damage claim",
        "Claim settlement",
        "Notified Crops",
        "Natural calamities",
        "Drought",
        "Flood",
        "Hailstorm",
        "Cyclone",
        "Heavy and unseasonal rains",
        "Weather attack",
        "Attack of disease and pests",
        "Pest attack",
        "Pest protection",
        "Premium for Kharif crops",
        "Premium for Rabi crops",
        "Loss",
        "Adverse effects on crop",
        "Rakshak Helpline",
        "Self-declaration",
        "Loanee farmer",
    ],
}

DEFAULT_RESPONSE = "Sorry, I was not able to understand your query. Please provide me with more details about it and tell me about the scheme you want to ask information for.\nI have knowledge on the PM Kisan, Kisan Credit Card and PM Fasal Bima Yojana schemes. You can also select the scheme you want information on from the settings menu above."
WRONG_SCHEME_RESPONSE = "Sorry, it seems like you are asking a question on a different scheme ({found_scheme_name}) than what you have selected ({scheme_name}). Please select the correct scheme from the options above."
MULTIPLE_SCHEME_RESPONSE = "Sorry, it seems like you are asking a question on multiple schemes ({found_scheme_name}). Please ask a question for each scheme separately."

######## PM Kisan application level flags #########
# Greeting message on farmer login and launch of the chatbot
GREETING_MESSAGE = """
Dear Beneficiary Name, Welcome to the PM Kisan Grievance resolution system!

Pradhan Mantri Kisan Samman Nidhi (PM Kisan) is a scheme launched by the Government of India in the year 2019 to provide eligible farmers with Rs. 6000 as benefit by the central Government of India. The payment is done on quarterly basis with Rs. 2000 being deposited as direct benefit deposit mode to farmers bank account.

If you have a grievance related to the PM Kisan scheme, you can raise it by following the below steps:
1. Visit the official website of the PM Kisan Samman Nidhi at https://pmkisan.gov.in/.
2. Login to the portal with your credentials.
3. Enter your name, email ID, phone number, and select the category of your grievance (Payment issues, Profile correction, Surrender the benefit, etc.).
4. Describe your grievance in detail, attach any supporting documents if required, and submit your grievance.

If you are not satisfied, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606. The helpline is available on all working days from 9:30 AM to 6:00 PM.
"""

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
        "If a farmer registered under the scheme does not receive any installment in any 4 monthly period for any reason, whether he / she will be able to receive the same later on?"
    ],
    ["Can farmers connect with PM Kisan through social media?"],
]
