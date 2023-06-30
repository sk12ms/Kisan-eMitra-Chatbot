######## Dataset directory locations ########
# PM-Kisan dataset base data directory
data_dir = "/home/users/chintan/data/PM-Kisan/"

# Golden dataset
# golden_dataset_filename = "Golden_records_grievances_Updated.xlsx"
golden_dataset_filename = "Golden_records_grievances_Updated_19th-June.xlsx"

# Grievance report dataset
grievance_report_filename = "05-31-2023-09:49:25::Grievance_Report.csv"

# Alpaca Cleaned dataset file location - for fine-tuning LLM
# NOTE: Alpaca cleaned data downloaded from: https://github.com/gururise/AlpacaDataCleaned/blob/main/alpaca_data_cleaned.json
alpaca_data_cleaned_filepath = "data/alpaca_data_cleaned.json"


######## PM Kisan application level flags #########
DEFAULT_QUERY_INPUT_LANGUAGE = "English"


######## LLM Model #########
llm_model_type = "gpt-3.5"
llm_original_model_name = "tiiuae/falcon-7b-instruct"
llm_finetuned_model_name = "tiiuae/falcon-7b"
llm_model_checkpoint = "/home/users/chintan/falcontune/falcontune/falcon_peft_checkpoints/checkpoint-250"
#llm_model_checkpoint = "/home/users/chintan/falcontune/falcontune/falcon_peft_checkpoints_2023-06-21-12-28-19/checkpoint-250"
max_new_tokens = 250
temperature = 0.5
top_p = 0.9
do_sample = True
LAST_N_HISTORY = 5      # Last N query-response to store in the history per session

# Greeting message on farmer login and launch of the chatbot
GREETING_MESSAGE = """
Dear Beneficiary, Welcome to the PM Kisan Grievance resolution system!

The PM Kisan scheme is a government scheme launched in India in 2019. It is aimed at providing financial assistance to small and marginal farmers to support their livelihoods and to ensure their income security. Under the scheme, eligible farmers receive a direct income support of ₹6,000 per year in three equal installments of ₹2,000 each. The scheme is implemented by the Ministry of Agriculture and Farmers Welfare, Government of India, and is funded entirely by the Government of India. The scheme is open to all farmers except those who are already covered under similar schemes such as the National Pension Scheme and the Employees’ State insurance scheme. The scheme is expected to benefit around 12 crore small and marginal farmer families in the country.

If you have a grievance related to the PM Kisan scheme, you can raise it grievance by following these steps:
1. Visit the official website of the PM KISAN SAMMAN NIDHI https://pmkisan.gov.in/.
2. Login to the portal with your credentials.
3. Enter your name, email ID, phone number, and select the category of your grievance (Payment issues, Profile correction, Surrender the benefit, etc.).
4. Describe your grievance in detail in the message box provided.
5. Attach any supporting documents if required.
6. Click on the “Submit” button to submit your grievance.

If you are still not satisfied, please contact PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.
"""


LLM_GPT_MODEL_NAME = "gpt-3.5-turbo"
LLM_RESPONSE_MAX_TOKENS = 512

# Supported Indian laguages for translating the English text to Indian language
# NOTE: Add mappings here to add the support for any other Indic language
INDIC_LANGUAGE = {
    "Hindi": "hi",
    "Gujarati": "gu",
    "Kannada": "kn",
    "Marathi": "mr",
    "Panjabi": "pa",
    "Bengali": "bn",
    "Telugu": "te",
    "Tamil": "ta",
    "Malayalam": "ml",
}
