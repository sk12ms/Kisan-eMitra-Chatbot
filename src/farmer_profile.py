import base64
import json
import random
import string

import pandas as pd
import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

import src.constants as constants_utils
import src.utils as utils
from src.logger_utils import logger

logger = logger.getLogger(__name__)


class FARMER_PROFILE:
    def __init__(self) -> None:
        # Instantiate utils object
        self.utils_obj = utils.UTILS()

        # Base URL to get the farmer profile
        self.base_url = constants_utils.FARMER_PROFILE_API_BASE_URL

    def get_unique_key(self, max_size=15):
        chars = string.ascii_lowercase
        data = bytearray(random.randint(1, 255) for _ in range(max_size))
        result = "".join(chars[b % len(chars)] for b in data)
        return result.upper()

    def encrypt(self, text_to_encrypt, key):
        block_size = 128  # AES.block_size
        key_bytes = key.encode("utf-8")
        key_bytes = key_bytes[:16]  # Use only the first 16 bytes as the key
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv=key_bytes)
        padded_text = pad(
            text_to_encrypt.encode("utf-8"), block_size=block_size, style="pkcs7"
        )
        encrypted_text = cipher.encrypt(padded_text)
        encoded_string = base64.b64encode(encrypted_text).decode("utf-8")
        return encoded_string

    def decrypt(self, text_to_decrypt, key):
        key_bytes = key.encode("utf-8")
        key_bytes = key_bytes[:16]  # Use only the first 16 bytes as the key
        encrypted_data = base64.b64decode(text_to_decrypt)
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv=key_bytes)
        decrypted_text = cipher.decrypt(encrypted_data)
        return decrypted_text.decode("utf-8")

    # Usage:
    # get_profile("Ben_Id", "AAXXXXXXXXX")
    # get_profile("Aadhar", "XXXXXXXXXXXX")
    # get_profile("Mobile", "XXXXXXXXXX")
    # get_profile("MobileAadhar", "XXXXXXXXXXXXXX")
    def get_profile(self, types, values):
        params = f'{{"Types": "{str(types)}", "Values": "{str(values)}", "Token": "FHGBHFYBT268Gpf37hmJ6RY"}}'
        key = self.get_unique_key(max_size=16)
        response = self.encrypt(params, key)

        params = {"EncryptedRequest": f"{response}@{key}"}
        response = requests.post(
            url=self.base_url, json=params, headers={"Content-Type": "application/json"}
        )
        output = response.json()["d"]["output"]
        profile_string = repr(self.decrypt(output, key))
        index = profile_string.index("}")
        profile = json.loads(profile_string[1 : index + 1])  # noqa: E203
        return profile

    def get_dummy_farmer_profile(self, format="dict", user_id=7533641):
        # Basic info
        self.Sr_No: int = user_id
        self.Farmer_Name: str = "Rama Krishna"
        self.DOB: str = "2000-11-11"
        self.Age: int = random.randint(25, 100)
        self.Gender: str = random.choice(["Male", "Female"])
        self.MobileNo: int = 9898949594

        # Aadhar details
        self.AadharNo: int = 1234567890987654
        self.AadharRegMobile: int = 9898949594  # Aadhaar linked mobile number
        self.AadharFlag: int = random.randint(
            0, 1
        )  # To determine whether Aadhar ID is utilized or a different form of identification is employed. Yes: Aadhar ID, NO: alternative ID is used
        self.Aadhar_CorrectionStatus: str = "NULL"  # TODO When to use?
        self.Aadhaar_Status_UpdatedOn: str = (
            "2023-01-01"  # When was the aadhar details updated?
        )
        self.Aadhar_Authentication: str = random.choice(
            ["Y", "N"]
        )  # if Aadhar authentication is done or not during the payment to the beneficiary?

        # Bank related
        self.BankName: str = random.choice(["SBI", "HDFC Bank", "ICICI Bank"])
        self.Bank_Account_Number: str = "589232342343"
        self.IFSC_Code: str = "SBI00004511"
        self.AccountType: str = random.choice(
            ["SB", "SBA", "NULL"]
        )  # TODO: what all values are possible?
        self.BankORPostoffice: str = random.choice(
            ["SBI", "HDFC", "ICICI", "UNION BANK OF INDIA"]
        )  # Bank Name or Post office Name which associted with e-KYC
        self.AccountCorrectionCode: str = random.choice(
            ["E024", "E023", "E022", "NULL"]
        )  # Account-related changes in Code   TODO: is it bank account related field? When to use this field?
        self.AccountCorrectionStatus: str = random.choice(
            ["0", "NULL"]
        )  # Account-related changes in status   TODO: is it bank account related field? When to use this field?
        self.Duplicate_BankAccount: int = random.randint(
            0, 1
        )  # if farmer have another bank account or not

        # Payment related
        self.BankPaymentStatus: str = random.choice(
            ["done", "failed"]
        )  # NOTE: when to use this field?
        self.Bank_CreditDate: str = (
            "2023-01-01"  # date on which the payment has been made in the given bank
        )
        self.UTR_Number: str = "7986197527"  # transaction reference number
        self.UniqueCreditTransactionID: str = (
            "K021903006975"  # NOTE: it is same similar like UTR_Number
        )
        self.PaymentMode: str = random.choice(
            ["Aadhar", "ACCOUNT"]
        )  # Is this adhar based payment or account?   TODO: what all values possible?
        self.PaymentMethod: str = random.choice(
            ["NEFT", "IMPS"]
        )  # what is the payment method? NEFT, IMPS, etc. TODO: what all values possible?
        self.Is_transfered: str = random.choice(
            ["Y", "N", "NULL"]
        )  # Installement tranferred in Beneficary account or not  TODO: what all values possible?
        self.Latest_InstallmentNo: int = random.randint(
            1, 20
        )  # Installment Number for benificiary
        self.LatestInstallmentPaid: int = random.randint(
            1, 20
        )  # which installments (1 to 13) have been paid.    TODO: how it is different from latest_installment_no?
        self.Reason_NotTransfer2PFMS: str = ""  # Reason for the non-transfer of funds to the Public Financial Management System (PFMS)
        self.Reason_NotTransfer2PFMS_Status: int = random.randint(
            1, 4
        )  # Status for the non-transfer of funds to the Public Financial Management System (PFMS)
        self.StopPaymentCode: str = random.choice(
            ["E001", "E002", "NULL"]
        )  # Reason why the payment has been stopped. Are there any criteria that the farmer has not fulfilled? TODO: what all values possible?
        self.StopPaymentStatus: int = random.randint(
            1, 4
        )  # Status indicating why the payment has been stopped. Is there any criteria that the farmer has not fulfilled?
        self.StoppaymentReasonCode: int = random.randint(
            0, 100
        )  # reason for the payment suspension/stop
        self.Stoppayment_installment: int = random.randint(
            0, 2
        )  # The installment number at which the stoppage of payment occurs.
        self.Stoppayment_date: str = "2023-01-01"  # Installment payments are halted on a specific date due to a specific reason.
        self.Stoppayment_ReleaseDate: str = (
            "2023-01-01"  # The release date of the installment payment suspension.
        )
        self.TransactionFailureCode: str = random.choice(
            ["E002", "NULL"]
        )  # If a payment fails, what is the failure code
        self.TransactionFailureStatus: int = random.randint(
            0, 1
        )  # If a payment fails, what is the failure status
        self.PaymentFailureCode: str = random.choice(
            ["71", "R13", "R90", "68"]
        )  # NOTE: it is same as transaction_failure_code
        self.PaymentFailureReason: str = random.choice(
            [
                "Invalid account(NRE/PPF/CC/Loan/FD)",
                "INSUFFICIENT FUNDS",
                "DEEMED SUCCESS",
                "A/c Blocked or Frozen",
            ]
        )  # why the payment failed?
        self.InvalidAccountTypeCode: str = (
            ""  # Suggests that there is an issue with the account type and it's code
        )
        self.InvalidAccountTypeStatus: int = random.randint(
            1, 4
        )  # Suggests that there is an issue with the account type and it's status
        self.NPCI_Status: int = random.randint(
            0, 4
        )  # Aadhaar based payment  status from NPCI
        self.Payment_Refund: int = random.randint(
            1, 4
        )  # flag for payment refund or not NOTE: Refund to whom farmer or Govt. account?
        self.Total_Due_Installment: int = random.randint(
            1, 10
        )  # how many installments are yet to be paid

        # KYC related
        self.ekyc: bool = random.choice(
            ["Y", "N"]
        )  # Has the e-KYC been completed or not?
        self.Ekyc_Mobile: int = 9898949594  # e-KYC mobile number

        # Farmer metadata related
        self.Farmer_Category: str = random.randint(1, 5)  # General / Others / SC / ST
        self.Farmer_Type: int = random.randint(
            1, 2
        )  # This is to ascertain whether the individual is a farmer who has cultivated land or not.
        self.Ownership_Single_Joint: int = random.randint(
            0, 1
        )  # This is for land ownership type

        # Eligibility and Exclusion criteria related
        self.BeneficiaryStatus: str = random.choice(
            ["ACCP"]
        )  # TODO: what all values possible? NULL, ACCP, PEND, RJCT?
        self.IsActive: bool = random.choice([True, False])  # Farmer is active or not
        self.Date_of_Eligibility: str = (
            "2023-01-01"  # When beneficiary got eligible for this scheme
        )
        self.InEligible_Flag: int = random.randint(
            0, 10
        )  # whether he/she is eligible or not
        self.Ineligibility_Request_Date: str = (
            "2023-01-01"  # when did the beneficiary requested for ineligibility?
        )
        self.Date_Of_Ineligibility: str = (
            "2023-01-01"  # NOTE: how this is different from Ineligibility_Request_Date?
        )
        self.Ineligibility_Revocation: bool = random.choice(
            [True, False]
        )  # Ineligiblity revocation flag: Yes or No.  NOTE when it is used?
        self.IncomeTax_Flag: int = random.randint(0, 1)  # Income tax filed or not
        self.Pensioners_flag: int = random.randint(
            0, 1
        )  # Does he/she qualify as a pensioner or not?
        self.Death_flag: int = random.randint(
            0, 9
        )  # whether he/she is alive or deceased.
        self.Date_of_Death: str = "2023-01-01"  # when the beneficiary expired

        # Address and geo-location related
        self.VillageCode: int = 193310
        self.TownCode: int = 232
        self.WardCode: int = 232
        self.BlockCode: int = 868
        self.Sub_District_Code: int = 965
        self.DistrictCode: int = 123
        self.StateCode: int = 9
        self.PinCode: str = "394101"

        # PM Kisan portal registration related
        self.Created_Date: str = "2023-01-01"  # Farmer Registration date
        self.Reg_Date: str = (
            "2023-01-01"  # Farmer Registration date = Same as above. NOTE remove?
        )

        # Misc
        self.State_Ref_Number: str = "123"  # Unqiue ref id for state for DB
        self.Remarks: str = (
            ""  # The details of the remark provided by the department user
        )
        self.UnderPhysicalVerification: int = random.randint(
            0, 1
        )  # Farmer verification done or not.   NOTE what all values possible?
        self.IsPMKMY: bool = random.choice(
            [True, False]
        )  # if the beneficiary has availed the benefits of the Pradhan Mantri Kisan Maandhan Yojana or not?
        self.PMKMY_ID: int = 123123  # Pradhan Mantri Kisan Maandhan Yojna ID
        self.AgencyID: str = "1231"  # Unique identifier for PM Kisan agency
        self.AgencyName: str = "Department of Agriculture - Gujarat"  # The name of the agency responsible for managing the rollout of the PM Kisan Scheme.
        self.SchemeCode: int = 3624  # Scheme code of the scheme

        # PM Kisan Officer details (these details must be of the area officer nearby the farmer)
        self.OfficerName: str = "Officer ABC"
        self.OfficerMobileNumber: int = 9878979789
        self.OfficerAddress: str = "PM Kisan Officer, XYZ town, ABC sub-district, DEF district, Gujarat, Pin code: 394101"

        # Derived fields
        self.ineligibility_reason: str = random.choice(
            [
                "there are multiple beneficiaries from the same family",
                "you don't own any land as per our records",
                "your e-KYC is pending",
                "you have been identified as a tax payer",
                "you are an institutional land holder",
                "you are a Former Constitutional Post Holder",
                "you are a Constitutional Position Holder",
                "you are an employer of State/Central/ Local Bodies/ PSU",
                "you are a Superannuated/Retired Pensioner",
                "you are a Registered Professional",
                "you are an NRI",
                "the beneficairy does not belongs to our state",
                "the land ownership does not stand in the beneficiary's name",
                "the head of the family already receives the benefit of the scheme",
                "you are using the land other than agriculture",
                "you are an underage",
                "you are a land owner after 01-02-2019",
            ]
        )  # Reason why the beneficiary is ineligible. TODO: This reason has to be DERIVED based on the value/status of other fields.

        self.is_missing_requirements: bool = False  # random.choice([True, False])      # are there any missing requirements which beneficiary need to submit and fulfill
        self.missing_requirements_reason: str = random.choice(
            [
                "aadhar to bank linking is pending",
                "mobile to aadhar seeding is missing",
                "bank details are missing",
                "e-KYC is missing",
            ]
        )  # What is missing in the beneficiary profile?

        if format == "dict":
            return self.__dict__
        else:
            return self

    def load_farmer_profile(self):
        filename = "data/db_schema/pm_kisan_sample_db_dump_wadhwani.xlsx"

        # Load Kisan details data
        logger.info("Loading data from dbt_kisan_details table...")
        self.kisan_details = self.utils_obj.load_data_to_df(
            filename, file_type="xlsx", sheet_name="dbt_kisan_details", fillna=True
        )
        # Convert all Datetime timestamp columns to string datetime format
        self.kisan_details = (
            self.utils_obj.convert_datetimestamp_columns_to_datetime_string(
                self.kisan_details, fillna=True
            )
        )

        # Load Kisan Details Flag data
        logger.info("Loading data from DBT_Kisan_Details_Flag table...")
        self.kisan_details_flag = self.utils_obj.load_data_to_df(
            filename, file_type="xlsx", sheet_name="DBT_Kisan_Details_Flag", fillna=True
        )
        # Convert all Datetime timestamp columns to string datetime format
        self.kisan_details_flag = (
            self.utils_obj.convert_datetimestamp_columns_to_datetime_string(
                self.kisan_details_flag, fillna=True
            )
        )

        # Load beneficiary installments transactions data
        logger.info("Loading data from BenTransactionInstallments_1 table...")
        self.beneficiary_installments_transactions = self.utils_obj.load_data_to_df(
            filename,
            file_type="xlsx",
            sheet_name="BenTransactionInstallments_1",
            fillna=True,
        )
        # Convert all Datetime timestamp columns to string datetime format
        self.beneficiary_installments_transactions = (
            self.utils_obj.convert_datetimestamp_columns_to_datetime_string(
                self.beneficiary_installments_transactions, fillna=True
            )
        )

    def get_farmer_profile_from_db(self, user_id, format="dict"):
        logger.info(f"Retrieving farmer profile for farmer serial number: {user_id}")

        # Get dbt_kisan_details details
        farmer_details = self.kisan_details[self.kisan_details.Sr_No == user_id]
        # Get DBT_Kisan_Details_Flag details
        farmer_flag_details = self.kisan_details_flag[
            self.kisan_details_flag.Reg_SrNo == user_id
        ]
        # Get BenTransactionInstallments_1 details
        farmer_flag_reg_no = farmer_flag_details.Reg_No.unique()[0]
        farmer_installment_transaction_details = (
            self.beneficiary_installments_transactions[
                self.beneficiary_installments_transactions.reg_no == farmer_flag_reg_no
            ]
        )

        if format == "dict":
            farmer_profile = self.utils_obj.df_to_dict_or_json(farmer_details)[0]
            # Concatenate other dicts
            farmer_profile.update(
                self.utils_obj.df_to_dict_or_json(farmer_flag_details)[0]
            )
            farmer_profile.update(
                self.utils_obj.df_to_dict_or_json(
                    farmer_installment_transaction_details
                )[0]
            )

        elif format == "df":
            farmer_profile = farmer_details.copy()
            # Concatenate other dataframes
            farmer_profile = pd.merge(
                farmer_profile,
                farmer_flag_details,
                how="left",
                left_on=["Sr_No"],
                right_on=["Reg_SrNo"],
            )
            farmer_profile = pd.merge(
                farmer_profile,
                farmer_installment_transaction_details,
                how="left",
                left_on=["Reg_No"],
                right_on=["reg_no"],
            )

        # ############# TODO: Below code need to be removed and replaced by the DB extracted values #############
        # Add dummy fields. TODO: these fields should come from DB or Predefined
        if "OfficerName" not in farmer_profile:
            farmer_profile["OfficerName"] = "Shri ABC"

        if "OfficerMobileNumber" not in farmer_profile:
            farmer_profile["OfficerMobileNumber"] = 9809898989

        if "OfficerAddress" not in farmer_profile:
            farmer_profile[
                "OfficerAddress"
            ] = f"PM Kisan Officer, {farmer_profile['VillageCode']} village, {farmer_profile['BlockCode']} block, {farmer_profile['Sub_District_Code']} sub-district, {farmer_profile['DistrictCode']} district, {farmer_profile['StateCode']}, Pincode: {farmer_profile['PinCode']}"

        if "is_missing_requirements" not in farmer_profile:
            farmer_profile["is_missing_requirements"] = False

        if "missing_requirements_reason" not in farmer_profile:
            farmer_profile["missing_requirements_reason"] = random.choice(
                [
                    "aadhar to bank linking is pending",
                    "mobile to aadhar seeding is missing",
                    "bank details are missing",
                    "e-KYC is missing",
                ]
            )

        if "ineligibility_reason" not in farmer_profile:
            farmer_profile["ineligibility_reason"] = random.choice(
                [
                    "there are multiple beneficiaries from the same family",
                    "you don't own any land as per our records",
                    "your e-KYC is pending",
                    "you have been identified as a tax payer",
                    "you are an institutional land holder",
                    "you are a Former Constitutional Post Holder",
                    "you are a Constitutional Position Holder",
                    "you are an employer of State/Central/ Local Bodies/ PSU",
                    "you are a Superannuated/Retired Pensioner",
                    "you are a Registered Professional",
                    "you are an NRI",
                    "the beneficairy does not belongs to our state",
                    "the land ownership does not stand in the beneficiary's name",
                    "the head of the family already receives the benefit of the scheme",
                    "you are using the land other than agriculture",
                    "you are an underage",
                    "you are a land owner after 01-02-2019",
                ]
            )  # Reason why the beneficiary is ineligible. TODO: This reason has to be DERIVED based on the value/status of other fields.

        # ############# TODO: Above code need to be removed and replaced by the DB extracted values #############

        return farmer_profile
