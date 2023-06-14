import glob
import logging
import os
import pandas as pd
import json
import warnings

import constants as constants_utils
import utils as utils

logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


class DATA_LOADER:
    def __init__(self):
        # Instantiate UTILS class object
        self.utils_obj = utils.UTILS()

        # PM-Kisan Grievance Golden dataset filepath
        self.golden_dataset_filepath = os.path.join(
            constants_utils.data_dir, constants_utils.golden_dataset_filename)
        # PM-Kisan Grievance Golden dataset CLEANED filepath
        self.golden_dataset_cleaned_json_filepath = f"{self.golden_dataset_filepath.split('.')[0]}.json"

    
    def load_golden_dataset(self):
        df = pd.read_excel(self.golden_dataset_filepath, engine='openpyxl')
        df.columns = ['sr_no', 'query', 'query_category', 'response', 'keywords', 'remarks']
        df = df[['query', 'query_category', 'response', 'keywords', 'remarks']]
        df.to_json(self.golden_dataset_cleaned_json_filepath, orient='records', lines=True)

    
    def clean_golden_dataset_to_alpaca_format(self):
        # def load_json_file():
        #     f = open(self.golden_dataset_cleaned_json_filepath)
        #     for line in f:
        #         line = line.strip()
        #         json_line = json.loads(line)

        # Load CLEANED JSON Golden dataset
        df = pd.read_json(self.golden_dataset_cleaned_json_filepath, lines=True)
        df.columns = ['instruction', 'input', 'output', 'keywords', 'remarks']
        df.to_json(self.golden_dataset_cleaned_json_filepath, orient='records', lines=True)


dataLoaderObj = DATA_LOADER()
# dataLoaderObj.load_golden_dataset()
dataLoaderObj.clean_golden_dataset_to_alpaca_format()
