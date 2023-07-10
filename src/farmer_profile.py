import random

class FARMER_PROFILE:
    def __init__(self) -> None:
        # Basic info
        self.beneficiary_id: int = random.randint(1, 1000)
        self.beneficiary_name: str = "XYZ Kumar"
        self.date_of_birth: str = "2000-11-11"
        self.age: int = random.randint(1, 100)
        self.gender: str = random.choice(["Male", "Female"])
        self.mobile_number: int = 9898949594

        # Aadhar details
        self.aadhar_number: int = 1234567890987654
        self.aadhar_reg_mobile: int = 9898949594    # Aadhaar linked mobile number
        self.aadhar_flag: str = random.choice(["Yes", "No"])  # To determine whether Aadhar ID is utilized or a different form of identification is employed. Yes: Aadhar ID, NO: alternative ID is used
        self.aadhar_correction_status: int = random.randint(0, 5)  # TODO When to use?
        self.aadhar_status_updated_on: str = "2023-01-01"  # When was the aadhar details updated?
        self.aadhar_authentication: str = random.choice(["Yes", "No"])     # if Aadhar authentication is done or not.

        # Bank related
        self.bank_name: str = random.choice(["SBI", "HDFC Bank", "ICICI Bank"])
        self.bank_account_number: str = "589232342343"
        self.ifsc_code: str = "SBI00004511"
        self.bank_account_type: str = random.choice(["Savings", "Current", "OD"])    # NOTE: what all values are possible?
        self.bank_or_post_office: str = random.choice(["SBI", "HDFC", "ICICI"])   # Bank Name or Post office Name which associted with e-KYC
        self.account_correction_code: str = ""      # Account-related changes in Code   NOTE: is it bank account related field?
        self.account_correction_status: int = random.randint(0, 4)     # Account-related changes in status   NOTE: is it bank account related field?
        self.duplicate_bank_account: int = random.randint(0, 1)    # if farmer have another bank account or not

        # Payment related
        self.bank_payment_status: str = random.choice(["done", "failed"])  # NOTE: when to use this field?
        self.bank_credit_date: str = "2023-01-01"   # date on which the payment has been made in the given bank
        self.utr_number: str = "123UASDF12312"      # transaction reference number
        self.unique_credit_transaction_id: str = "123UASDF12312"    # NOTE: is it same similar like UTR_Number?
        self.payment_mode: str = random.choice(["aadhar", "bank"])   # Is this adhar based payment or account?   NOTE: what all values possible?
        self.payment_method: str = random.choice(["NEFT", "IMPS"])   # what is the payment method? NEFT, IMPS, etc.
        self.is_transferred: str = ""       # Installement tranferred in Beneficary account or not  NOTE: what all values possible?
        self.latest_installment_no: int = random.randint(1, 10)     # Installment Number for benificiary
        self.latest_installment_paid: int = random.randint(1, 10)     # which installments (1 to 13) have been paid.    NOTE how it is different from latest_installment_no?
        self.reason_not_transfer2PFMS: str = ""     # Reason for the non-transfer of funds to the Public Financial Management System (PFMS)
        self.reason_not_transfer2PFMS_status: int = random.randint(1, 4)     # Status for the non-transfer of funds to the Public Financial Management System (PFMS)
        self.stop_payment_code: str = "Marked as stop payment"    # Reason why the payment has been stopped. Are there any criteria that the farmer has not fulfilled?
        self.stop_payment_status: int = random.randint(1, 4)  # Status indicating why the payment has been stopped. Is there any criteria that the farmer has not fulfilled?
        self.stop_payment_reason_code: int = random.randint(1, 3)      # reason for the payment suspension/stop
        self.stop_payment_installment: str = ""     # The installment number at which the stoppage of payment occurs.
        self.stop_payment_date: str = ""     # Installment payments are halted on a specific date due to a specific reason.
        self.stop_payment_release_date: str = ""     # The release date of the installment payment suspension.
        self.transaction_failure_code: str = ""     # If a payment fails, what is the failure code
        self.transaction_failure_status: int = random.randint(1, 4)    # If a payment fails, what is the failure status
        self.payment_failure_code: str = ""     # NOTE: is it same as transaction_failure_code?
        self.payment_failure_reason: str = ""     # why the payment failed?
        self.invalid_account_type_code: str = ""    # Suggests that there is an issue with the account type and it's code
        self.invalid_account_type_status: int = random.randint(1, 4)   # Suggests that there is an issue with the account type and it's status
        self.npci_status: int = 1   # Aadhaar based payment  status from NPCI
        self.payment_refund: int = random.randint(1, 4)    # flag for payment refund or not NOTE: Refund to whom farmer or Govt. account?
        self.total_due_installment: int = random.randint(1, 10)     # how many installments are yet to be paid

        # KYC related
        self.ekyc: bool = random.choice([True, False])  # Has the e-KYC been completed or not?
        self.ekyc_success: bool = random.choice([True, False])  # E-KYC done sucessfully or not?    NOTE: is it same as the ekyc?
        self.ekyc_mobile_number: int = 9898949594   # e-KYC mobile number

        # Farmer metadata related
        self.farmer_category: str = random.choice(["General", "Others", "SC", "ST"])   # General / Others / SC / ST
        self.farmer_type: int = random.randint(1, 4)   # This is to ascertain whether the individual is a farmer who has cultivated land or not.
        self.ownership_single_joint: int = random.randint(0, 1)    # This is for land ownership type

        # Eligibility and Exclusion criteria related
        self.beneficiary_status: str = random.choice(["ACCP"])   # TODO: what all values possible? NULL, ACCP, PEND, RJCT?
        self.is_active: bool = random.choice([True, False])     # Farmer is active or not
        self.date_of_eligibility: str = "2023-01-01"    # When beneficiary got eligible for this scheme
        self.ineligible_flag: int = random.randint(0, 1)   # whether he/she is eligible or not
        self.ineligibility_request_date: str = "2023-01-01"     # when did the beneficiary requested for ineligibility?
        self.date_of_ineligibility: str = "2023-01-01"      # NOTE: how this is different from ineligibility_request_date?
        self.ineligibility_revocation: bool = random.choice([True, False])     # Ineligiblity revocation flag: Yes or No.  NOTE when it is used?
        self.ineligibility_reason: str = random.choice(["there are multiple beneficiaries from the same family", "you don't own any land", "your e-KYC is pending as"])    # Reason why the beneficiary is ineligible.
        self.income_tax_flag: int = random.randint(0, 1)   # Income tax filed or not
        self.pensioners_flag: int = random.randint(0, 1)   # Does he/she qualify as a pensioner or not?
        self.death_flag: int = random.randint(0, 1)    # whether he/she is alive or deceased.
        self.date_of_death: str = "2023-01-01"  # when the beneficiary expired

        # Address and geo-location related
        self.village_code: int = 232
        self.town_code: int = 232
        self.ward_code: int = 232
        self.block_code: int = 232
        self.sub_district_code: int = 232
        self.district_code: int = 232
        self.state_code: int = 232
        self.pincode: str = "394101"

        # PM Kisan portal registration related
        self.created_date: str = "2023-01-01"   # Farmer Registration date
        self.reg_date: str = "2023-01-01"   # Farmer Registration date = Same as above. NOTE remove?

        # Misc
        self.state_ref_number: str = "123"  # Unqiue ref id for state for DB
        self.remarks: str = ""      # The details of the remark provided by the department user
        self.under_physical_verification: int = random.randint(0, 1)   # Farmer verification done or not.   NOTE what all values possible?
        self.is_PMKMY: bool = random.choice([True, False])     # if the beneficiary has availed the benefits of the Pradhan Mantri Kisan Maandhan Yojana or not?
        self.PMKMY_ID: int = 123123     # Pradhan Mantri Kisan Maandhan Yojna ID
        self.agency_id: str = "1231"    # Unique identifier for PM Kisan agency
        self.agency_name: str = "PM Kisan Agency"    # The name of the agency responsible for managing the rollout of the PM Kisan Scheme.
        self.scheme_code: str = "ABC123"    # Scheme code of scheme

        # PM Kisan Officer details (these details must be of the area officer nearby the farmer)
        self.officer_name: str = "Officer ABC"
        self.officier_mobile_number: int = 9878979789
        self.officer_address: str = "PM Kisan Officer, XYZ town, ABC sub-district, DEF district, Gujarat, Pin code: 394101"

        # Derived fields
        self.is_missing_requirements: bool = False #random.choice([True, False])      # are there any missing requirements which beneficiary need to submit and fulfill
        self.missing_requirements_reason: str = random.choice(["aadhar to bank linking is pending", "mobile to aadhar seeding is missing", "bank details are missing", "e-KYC is missing"])    # What is missing in the beneficiary profile?


    def get_farmer_profile(self):
        return self.__dict__
