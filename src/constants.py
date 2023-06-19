######## Dataset directory locations ########
# PM-Kisan dataset base data directory
data_dir = "/home/users/chintan/data/PM-Kisan/"

# Golden dataset
golden_dataset_filename = "Golden_records_grievances_Updated.xlsx"

# Grievance report dataset
grievance_report_filename = "05-31-2023-09:49:25::Grievance_Report.csv"

# Alpaca Cleaned dataset file location - for fine-tuning LLM
# NOTE: Alpaca cleaned data downloaded from: https://github.com/gururise/AlpacaDataCleaned/blob/main/alpaca_data_cleaned.json
alpaca_data_cleaned_filepath = "data/alpaca_data_cleaned.json"


######## LLM Model #########
llm_model_type = "fine-tuned"
llm_original_model_name = "tiiuae/falcon-7b-instruct"
llm_finetuned_model_name = "tiiuae/falcon-7b"
llm_model_checkpoint = "/home/users/chintan/falcontune/falcontune/falcon_peft_checkpoints/checkpoint-250"
max_new_tokens = 250
temperature = 0.5
