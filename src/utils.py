import re
from urllib.parse import urlparse
import pandas as pd
import time
from functools import wraps

from src.logger_utils import logger
logger = logger.getLogger(__name__)


class UTILS:
    def __init__(self):
        pass


    def split_text(self, text):
        text = text.split(",")
        text = [t.strip() for t in text]
        return text


    def replace_newlines_and_spaces(self, text):
        # Replace all newline characters with spaces
        text = text.replace("\n", " ")
        # Replace multiple spaces with a single space
        text = re.sub(r"\s+", " ", text)
        return text


    def replace_spaces(self, text):
        # Replace multiple spaces with a single space
        text = re.sub(" +", " ", text)
        return text
    

    def load_data_to_df(
        self,
        filename,
        file_type="csv",
        sep=",",
        columns=[],
        sheet_name=None,
        clean_df=True,
        dropna=False,
        fillna=False,
        fillna_value="",
    ):
        if file_type in ["csv", "tsv"]:
            if columns:
                df = pd.read_csv(filename, sep=sep, names=columns)
            else:
                df = pd.read_csv(filename, sep=sep)
        elif file_type == "xlsx":
            if sheet_name:
                df = pd.read_excel(filename, engine='openpyxl', sheet_name=sheet_name)
            else:
                df = pd.read_excel(filename, engine='openpyxl')
        logger.info(f"df shape: {df.shape}")
        if clean_df:
            # Clean df
            df = self.clean_df(df, dropna=dropna, fillna=fillna, fillna_value=fillna_value)
        logger.info(f"df shape after cleaning: {df.shape}")
        return df
    

    def df_to_dict_or_json(self, df, dict_or_json="dict"):
        if dict_or_json == "dict":
            return df.to_dict(orient='records')
        elif dict_or_json == "json":
            return df.to_json(orient='records', lines=True)


    def clean_df(self, df, dropna=False, fillna=False, fillna_value=""):
        # import pdb; pdb.set_trace()
        if fillna:
            df.fillna(fillna_value, inplace=True)
        if dropna:
            df.dropna(inplace=True)
            # df = df[~df.isna()]
        df = df.drop_duplicates().reset_index(drop=True)
        return df
    

    def convert_datetimestamp_columns_to_datetime_string(self,
        df,
        datetime_types=["datetime", "datetime64", "datetime64[ns]", "datetimetz"],
        fillna=False,
        fillna_value=""
    ):
        logger.info(f"Converting date timestamp columns to date time string format...")
        # Convert all Datetime timestamp columns to string datetime format
        for col in df.select_dtypes(include=datetime_types).columns:
            col_series = pd.to_datetime(df[col], errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')
            df[col] = col_series.fillna(fillna_value) if fillna else col_series
        return df


    def validate_url_format(self, urls, url_type="urls"):
        valid_urls = []
        for url in urls:
            result = urlparse(url)
            # Check if the url is valid
            if all([result.scheme, result.netloc]):
                # Online PDF urls should end with .pdf extension
                if url_type == "online_pdf" and not url.endswith(".pdf"):
                    continue
                valid_urls.append(url)
        logger.info(f"Valid URLs are: {valid_urls}")
        return valid_urls
    


def timing(func):
    """
        This decorator prints the execution time for the decorated function.
        Usage:
            @timing
            def function(self):
                .....
                .....
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        logger.info("{} took: {} seconds".format(func.__name__, round(end - start, 2)))
        return result

    return wrapper

def remove_pii(input_string):
    digit_count = sum(c.isdigit() for c in input_string)
    if digit_count >= 9:  # Beneficiary ID has 9 digits and other IDs have more
        result = "".join(["X" if c.isdigit() else c for c in input_string])
        return result.strip()
    return input_string.strip()
