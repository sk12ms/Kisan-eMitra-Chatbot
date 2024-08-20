import warnings

from transformers import pipeline

import src.constants as constants_utils
import src.query_response_template as query_response_template
from src.logger_utils import logger

logger = logger.getLogger(__name__)

warnings.filterwarnings("ignore")


class LANGCHAIN_UTILS:
    def __init__(self):
        if (
            constants_utils.RESPONSE_GENERATION_METHOD == "intent_detection"
            and constants_utils.LLM_QUERY_INTENT_DETECTION_MODEL_NAME
            == "facebook/bart-large-mnli"
        ):
            self.classifier = pipeline(
                "zero-shot-classification",
                model=constants_utils.LLM_QUERY_INTENT_DETECTION_MODEL_NAME,
            )

    def detect_query_intent(self, query):
        logger.info("Detecting intent/type/category of the query...")

        # Detect query intent. Classifier always returns the lables in descending order of the relevancy score.
        query_intent = self.classifier(query, list(constants_utils.QUERY_TYPES.keys()))

        logger.info(
            f"Query intent with all labels and their scores: {dict(zip(query_intent['labels'], query_intent['scores']))}"
        )
        query_intent = query_intent["labels"][0]

        # Extract the final label
        query_intent = constants_utils.QUERY_TYPES[query_intent]

        logger.info(f"Intent of the query: {query_intent}")
        return query_intent

    def get_query_response(self, query_intent: str, farmer_profile):
        logger.info("Generating query response using templates...")

        response = "do not know"

        # Get the beneficiary eligibility status
        beneficiary_status = farmer_profile["BeneficiaryStatus"]

        # Some of the query response depends directly on the query intent like Surrender, Gender correction, Aadhar details correction, Farmer Profile correction - for these kind of queries, we do NOT need the reasoning to be checked from DB
        if query_intent in ["Greeting", "Invalid"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                "Invalid query response"
            ]

        elif query_intent == "Surrender":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Surrender"
            ]

        elif query_intent == "Account Holder Expired":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["RJCT"]["Dead"]

        elif query_intent == "Bank account Correction Required":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Bank account details correction"
            ]

        elif query_intent in [
            "Bank account not linked with aadhaar",
            "Bank account not enabled for DBT",
        ]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Bank account not linked with aadhaar"
            ]

        elif query_intent == "Beneficiary rejected by PFMS or Bank":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Beneficiary rejected by PFMS or Bank"
            ]

        elif query_intent == "Payment credited to wrong bank account":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Payment credited to wrong bank account"
            ]

        elif query_intent == "Bank account closed, blocked, or frozen":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Bank account closed, blocked, or frozen"
            ]

        elif query_intent == "Payment status not known":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Payment status not known"
            ]

        elif query_intent == "e-KYC Correction Required":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "e-KYC correction"
            ]

        elif query_intent == "Name Correction Required":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Name correction"
            ]

        elif query_intent == "DOB Correction Required":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "DOB correction"
            ]

        elif query_intent == "Gender Correction Required":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Gender correction"
            ]

        elif query_intent == "Mobile Correction Required":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Mobile number correction"
            ]

        elif query_intent in ["Marked as ineligible"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Marked as ineligible"
            ]

        elif query_intent == "Marked as dead":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Marked as dead"
            ]

        elif query_intent in ["Marked as inactive"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Marked as inactive"
            ]

        elif query_intent in ["Registration rejected"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Registration rejected"
            ]

        elif query_intent in ["Land verification pending"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"][
                "Land verification pending"
            ]

        else:  # queries that need REASONING from the farmer profile
            # Beneficiary Eligible
            if beneficiary_status == "ACCP":
                # Payment pending at <<district/state/block>> level
                if farmer_profile["BankPaymentStatus"] == "pending":
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Payment pending at <<district/state/block>> level"]

                # Insufficient funds
                elif farmer_profile["PaymentFailureReason"] == "INSUFFICIENT FUNDS":
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Insufficient funds"]

                # Bank account closed, blocked, or frozen
                elif farmer_profile["PaymentFailureReason"] == "A/c Blocked or Frozen":
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Bank account closed, blocked, or frozen"]

                # Bank account closed
                elif (
                    farmer_profile["PaymentFailureReason"]
                    == "Account Closed or Transferred"
                ):
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Bank account closed"]

                # Does not fulfil mandatory requirements
                elif farmer_profile["is_missing_requirements"]:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Does not fulfil mandatory requirements"]

                # Marked as stop payment
                # TODO: It's seen that farmer_profile["StopPaymentStatus"] comes as FLOAT whem loading DB data into dataframe. Need to handle properly.
                elif farmer_profile["StopPaymentStatus"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Marked as stop payment"]

                # Name mismatch as per Aadhar and hence required Name correction
                elif farmer_profile["Ekyc_DemoAuth_NameMismatch"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Name correction required"]

                # Internal stopped by State Department
                elif farmer_profile["internal_stop_dtm"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Internal stopped by State Department"]

                # Benefit Surrendered
                elif farmer_profile["BenefitSurrender_flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Benefit Surrendered"]

                # Invalid Gender found from DB
                elif farmer_profile["Gender"] not in ["M", "F", "T"]:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Invalid gender"]

                # UID not enabled for DBT
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["UID not enabled for DBT"]

                # Aadhaar Number is not seeded in NPCI
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 2:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Aadhaar Number not seeded in NPCI"]

                # UID disabled for DBT
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 3:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["UID disabled for DBT"]

                # UID cancelled by UIDAI
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 4:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["UID cancelled by UIDAI"]

                # In case if none of the above conditions are satisfied, give the Default response.
                else:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        "Default response"
                    ]

            # Beneficiary Ineligible
            elif beneficiary_status == "RJCT":
                # Institutional Land holder
                if farmer_profile["InEligible_Flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Institutional Land holder"]

                # Former Constitutional Post Holder
                elif farmer_profile["InEligible_Flag"] == 2:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Former Constitutional Post Holder"]

                # Constitutional Position Holder
                elif farmer_profile["InEligible_Flag"] == 3:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Constitutional Position Holder"]

                # Employees of State/Central/Local Bodies/PSU
                elif farmer_profile["InEligible_Flag"] == 4:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Employees of State/Central/Local Bodies/PSU"]

                # Superannuated/Retired Pensioner
                elif farmer_profile["InEligible_Flag"] == 5:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Superannuated/Retired Pensioner"]

                # Registered Professional
                elif farmer_profile["InEligible_Flag"] == 6:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Registered Professional"]

                # NRI
                elif farmer_profile["InEligible_Flag"] == 7:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["NRI"]

                # Beneficiary does not belongs to our state
                elif farmer_profile["InEligible_Flag"] == 8:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Beneficiary does not belongs to our state"]

                # Land Ownership does not stand in his/her name
                elif farmer_profile["InEligible_Flag"] == 9:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Land Ownership does not stand in his/her name"]

                # Head of the family already receives the benefit of the scheme
                elif farmer_profile["InEligible_Flag"] == 10:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Head of the family already receives the benefit of the scheme"]

                # Farmer got land less
                elif farmer_profile["InEligible_Flag"] == 11:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Farmer got land less"]

                # Land use other than agriculture
                elif farmer_profile["InEligible_Flag"] == 12:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Land use other than agriculture"]

                # Untraceable Beneficiary
                elif farmer_profile["InEligible_Flag"] == 13:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Untraceable Beneficiary"]

                # Underage
                elif farmer_profile["InEligible_Flag"] == 16:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Underage"]

                # Land Owner After 01-02-2019
                elif farmer_profile["InEligible_Flag"] == 18:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Land Owner After 01-02-2019"]

                # Marked as dead
                elif farmer_profile["Death_flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Marked as dead"]

                # Income Tax Payee
                elif farmer_profile["IncomeTax_Flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        beneficiary_status
                    ]["Income Tax Payee"]

                # In case if none of the above conditions are satisfied, give the Default response.
                else:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                        "Default response"
                    ]

        return response

    def get_bot_response(self, query_intent, farmer_profile):
        # logger.info(f"Generating response from machine IP: {request.client.host}")
        logger.info("Getting response from the chatbot...")
        logger.info(f"Query intent: {query_intent}")

        # Get the Query response based on the Farmer profile metadata available from DB
        response = self.get_query_response(query_intent, farmer_profile)

        if "do not know" in response.lower() or "don't know" in response.lower():
            response = query_response_template.QUERY_RESPONSE_TEMPLATE[
                "Default response"
            ]

        return response
