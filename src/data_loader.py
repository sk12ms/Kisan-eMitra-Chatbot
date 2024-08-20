import os

import pandas as pd

import src.constants as constants_utils
import src.utils as utils
from src.logger_utils import logger

logger = logger.getLogger(__name__)


class DATA_LOADER:
    def __init__(self):
        # Instantiate UTILS class object
        self.utils_obj = utils.UTILS()

        # PM-Kisan Grievance Golden dataset filepath
        self.golden_dataset_filepath = os.path.join(
            constants_utils.data_dir, constants_utils.golden_dataset_filename
        )
        # PM-Kisan Grievance Golden dataset CLEANED filepath
        self.golden_dataset_cleaned_json_filepath = (
            f"{self.golden_dataset_filepath.split('.')[0]}.json"
        )

        # Grievance report dataset filepath
        self.grievance_report_filepath = os.path.join(
            constants_utils.data_dir, constants_utils.grievance_report_filename
        )
        # PM-Kisan Grievance Report dataset CLEANED filepath
        self.grievance_report_dataset_cleaned_json_filepath = (
            f"{self.grievance_report_filepath.split('.')[0]}.json"
        )

    def load_data(self, filepath, file_type="csv"):
        if file_type == "csv":
            df = pd.read_csv(filepath)
        elif file_type == "xlsx":
            df = pd.read_excel(filepath, engine="openpyxl")
        elif file_type == "json":
            df = pd.read_json(filepath, lines=True)

        print(f"df.shape: {df.shape}")
        return df

    def convert_df_to_json(self, df, output_filepath):
        df.to_json(output_filepath, orient="records", lines=True)

    def process_golden_dataset(self, df):
        df.columns = ["sr_no", "query", "query_category", "response", "keywords"]
        # df = df[["query", "query_category", "response", "keywords", "remarks"]]
        df.rename(
            columns={
                "query": "instruction",
                "query_category": "input",
                "response": "output",
            },
            inplace=True,
        )

        df = df.drop_duplicates().reset_index(drop=True)
        print(f"df.shape: {df.shape}")
        return df

    def process_grievance_report_dataset(self, df):
        df = df[
            [
                "GrievanceCategory",
                "GrievanceDescription",
                "ActionRemarkByGrievanceOfficer",
            ]
        ]
        df.rename(
            columns={
                "GrievanceDescription": "instruction",
                "GrievanceCategory": "input",
                "ActionRemarkByGrievanceOfficer": "output",
            },
            inplace=True,
        )

        df = df.drop_duplicates().reset_index(drop=True)
        print(f"df.shape: {df.shape}")
        return df

    def clean_golden_dataset_to_alpaca_format(self):
        # def load_json_file():
        #     f = open(self.golden_dataset_cleaned_json_filepath)
        #     for line in f:
        #         line = line.strip()
        #         json_line = json.loads(line)

        # Load CLEANED JSON Golden dataset
        df = self.load_data(self.golden_dataset_cleaned_json_filepath, file_type="json")
        df.columns = ["instruction", "input", "output", "keywords", "remarks"]
        self.convert_df_to_json(df, self.golden_dataset_cleaned_json_filepath)

    def clean_dataset_to_alpaca_format(self, filepath, file_type="json"):
        # Load CLEANED JSON dataset
        df = self.load_data(filepath, file_type=file_type)
        df = df[["instruction", "input", "output"]]
        self.convert_df_to_json(df, filepath)


def get_golden_dataset():
    dataLoaderObj = DATA_LOADER()
    # Load and process Golden dataset
    df = dataLoaderObj.load_data(
        filepath=dataLoaderObj.golden_dataset_filepath, file_type="xlsx"
    )
    df = dataLoaderObj.process_golden_dataset(df)
    # Convert DF to JSON format
    dataLoaderObj.convert_df_to_json(
        df, dataLoaderObj.golden_dataset_cleaned_json_filepath
    )
    # Clean Golden dataset to Alpaca format so that it'd be used for fine-tuning
    dataLoaderObj.clean_dataset_to_alpaca_format(
        dataLoaderObj.golden_dataset_cleaned_json_filepath
    )


def get_grievance_dataset():
    dataLoaderObj = DATA_LOADER()
    # Load and process Grievance dataset
    df = dataLoaderObj.load_data(filepath=dataLoaderObj.grievance_report_filepath)
    df = dataLoaderObj.process_grievance_report_dataset(df)
    # Convert DF to JSON format
    dataLoaderObj.convert_df_to_json(
        df, dataLoaderObj.grievance_report_dataset_cleaned_json_filepath
    )
    # Clean Grievance Report dataset to Alpaca format so that it'd be used for fine-tuning
    dataLoaderObj.clean_dataset_to_alpaca_format(
        dataLoaderObj.grievance_report_dataset_cleaned_json_filepath
    )


get_golden_dataset()
# get_grievance_dataset()
