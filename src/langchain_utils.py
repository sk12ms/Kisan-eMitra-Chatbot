from langchain.chains.summarize import load_summarize_chain
from langchain.docstore.document import Document
from langchain import HuggingFacePipeline
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from langchain import PromptTemplate, LLMChain
from langchain.memory import ConversationBufferWindowMemory
import openai

import  time
import logging
logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

import src.constants as constants_utils
import src.query_response_template as query_response_template

import warnings
warnings.filterwarnings('ignore')

# Voice assistant: https://python.langchain.com/en/latest/use_cases/chatbots/voice_assistant.html


class LANGCHAIN_UTILS:
    def __init__(self):
        self.template = """Assistant is a large language model.

            Assistant is designed to be able to assist with a wide range of tasks, from answering simple questions to providing in-depth explanations and discussions on a wide range of topics. As a language model, Assistant is able to generate human-like text based on the input it receives, allowing it to engage in natural-sounding conversations and provide responses that are coherent and relevant to the topic at hand.

            Assistant is constantly learning and improving, and its capabilities are constantly evolving. It is able to process and understand large amounts of text, and can use this knowledge to provide accurate and informative responses to a wide range of questions. Additionally, Assistant is able to generate its own text based on the input it receives, allowing it to engage in discussions and provide explanations and descriptions on a wide range of topics.

            Overall, Assistant is a powerful tool that can help with a wide range of tasks and provide valuable insights and information on a wide range of topics. Whether you need help with a specific question or just want to have a conversation about a particular topic, Assistant is here to assist.

            Question: {human_input}
            Chatbot:"""

        # Clear CUDA cache
        torch.cuda.empty_cache()

        if constants_utils.LLM_QUERY_INTENT_DETECTION_MODEL_NAME == "facebook/bart-large-mnli":
            self.classifier = pipeline(
                "zero-shot-classification",
                model=constants_utils.LLM_QUERY_INTENT_DETECTION_MODEL_NAME,
            )

        if constants_utils.llm_model_type == "fine-tuned":
            # Load Finetuned LLM
            self.load_finetuned_llm()
        elif constants_utils.llm_model_type == "falcon-original":
            # Load Original LLM
            self.load_original_llm()


    def load_finetuned_llm(self):
        # Initialize Custom LLM
        self.model_name = constants_utils.llm_finetuned_model_name
        from transformers import BitsAndBytesConfig
        from peft import (
            prepare_model_for_kbit_training,
            PeftModel
        )

        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype="bfloat16",
            bnb_4bit_use_double_quant=False,
        )

        self.tokenizer = AutoTokenizer.from_pretrained(constants_utils.llm_finetuned_model_name)
        model = AutoModelForCausalLM.from_pretrained(
            constants_utils.llm_finetuned_model_name, quantization_config=bnb_config, device_map="auto", trust_remote_code=True
        )
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=False)
        
        self.llm = PeftModel.from_pretrained(model, constants_utils.llm_model_checkpoint)


    def load_original_llm(self):
        # Initialize Custom LLM
        self.model_name = constants_utils.llm_original_model_name
        
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            trust_remote_code=True,
            torch_dtype=torch.bfloat16,
            device_map="auto",
        )

        self.pipeline = pipeline(
            "text-generation", # task
            model=self.model,
            tokenizer=self.tokenizer,
            torch_dtype=torch.bfloat16,
            trust_remote_code=True,
            # load_in_4bit=True,
            device_map="auto",
            max_length=200,
            do_sample=True,
            top_k=10,
            num_return_sequences=1,
            eos_token_id=self.tokenizer.eos_token_id
        )

        self.llm = HuggingFacePipeline(pipeline=pipeline, model_kwargs={'temperature': 0})


    # Get the pre-context for the given beneficiary_id. Context comes from DB.
    def get_precontext_from_db(self, beneficiary_id):
        # 1. Initialize DB instance - should be done only once at the application level
        # 2. Query DB using beneficiary_id to get the metadata to build the context
        # 3. Build the context
        pass

    
    # Get the context for the query. Context can come from DB or KB.
    def get_context_from_db(self, query):
        return f"Human: {query}"

    
    def get_llm_chain(self):
        prompt = PromptTemplate(
            input_variables=["human_input"],
            template=self.template
        )

        memory = ConversationBufferWindowMemory(k=3, return_messages=True, memory_key="chat_history",ai_prefix = "Chatbot")

        llm_chain = LLMChain(
            llm=self.llm,
            prompt=prompt,
            memory=memory,
            verbose=False
        )

        return llm_chain


    def detect_query_intent(self, query):
        logger.info(f"Detecting intent/type/category of the query...")

        query_intent = ""

        # With Open-source LLM
        if constants_utils.LLM_QUERY_INTENT_DETECTION_MODEL_NAME == "facebook/bart-large-mnli":
            # Detect query intent. Classifier always returns the lables in descending order of the relevancy score.
            query_intent = self.classifier(query, constants_utils.QUERY_TYPES)
            logger.info(f"Query intent with all labels: {query_intent}")
            query_intent = query_intent["labels"][0]
        
        # With Closed-source Paid LLM
        elif constants_utils.LLM_QUERY_INTENT_DETECTION_MODEL_NAME == "gpt-3.5-turbo":
            conversations = [
                {"role": "system", "content": "You are a helpful AI assistant. You are supposed to detect the type of the query. Categorise query into any one of these categories: ['Installment not received', 'Gender correction', 'Account number is not correct', 'Farmer Profile correction', 'Surrender']. If the detected intent is not present in the list of categories, reply that I can't detect the intent."},
                
                # Installment not received type of queries
                {"role": "user", "content": "My Installment is pending"},
                {"role": "assistant", "content": "Installment not received"},
                
                {"role": "user", "content": "My bank account not receiving installment amount"},
                {"role": "assistant", "content": "Installment not received"},

                {"role": "user", "content": "I have not received my Installment"},
                {"role": "assistant", "content": "Installment not received"},

                
                # Name correction as per Aadhar
                {"role": "user", "content": "I want to update the name as per Aadhar"},
                {"role": "assistant", "content": "Name correction"},

                
                # Farmer profile correction
                {"role": "user", "content": "Correct my e-KYC account"},
                {"role": "assistant", "content": "Farmer Profile correction"},

                {"role": "user", "content": "I want to update my DOB in PM Kisan as per my DOB in Aadhaar"},
                {"role": "assistant", "content": "Farmer Profile correction"},

                
                # Gender correction type of queries
                {"role": "user", "content": "Installment not received as Gender is incorrect"},
                {"role": "assistant", "content": "Gender correction"},

                {"role": "user", "content": "Wrongly Mentioned Gender as Male"},
                {"role": "assistant", "content": "Gender correction"},

                {"role": "user", "content": "Correct Gender is not showing"},
                {"role": "assistant", "content": "Gender correction"},

                {"role": "user", "content": "Change my Gender Male to Female"},
                {"role": "assistant", "content": "Gender correction"},

                {"role": "user", "content": "As per Aadhar My Gender is Female, Correct my gender"},
                {"role": "assistant", "content": "Gender correction"},

                {"role": "user", "content": "Mistakenly entered gender as Female"},
                {"role": "assistant", "content": "Gender correction"},
                
                
                # Account number is not correct type of queries
                {"role": "user", "content": "Account Number changed but still showing old account"},
                {"role": "assistant", "content": "Account number is not correct"},

                {"role": "user", "content": "My PM Kisan benefit is going in the wrong account"},
                # {"role": "assistant", "content": "Account number is not correct"},
                {"role": "assistant", "content": "Payment credited to wrong bank account"},

                
                # Surrender type of queries
                {"role": "user", "content": "I am not a Farmer, I want to Surrender my PM Kisan Benefit"},
                {"role": "assistant", "content": "Surrender"},
                
                {"role": "user", "content": "I don’t want the benefit of the PM Kisan Scheme"},
                {"role": "assistant", "content": "Surrender"},

                {"role": "user", "content": "I am not Eligible for PM Kisan Scheme, I want to Surrender my PM Kisan Benefit"},
                {"role": "assistant", "content": "Surrender"},
            ]

            conversations.append({"role": "user", "content": query})

            # record the time before the request is sent
            start_time = time.time()
            
            # Call LLM API to detect the type/intent/category
            # TODO: Need to deprecate using OpenAI's API and use the in-house fine-tune open-source LLM
            query_intent = openai.ChatCompletion.create(
                model=constants_utils.LLM_GPT_MODEL_NAME,
                messages=conversations,
                temperature=0,
            ).choices[0].message.content

            # calculate the time it took to receive the response
            response_time = time.time() - start_time
            logger.info(f"Response received {response_time:.2f} seconds after the request to API")

            conversations.append({"role": "assistant", "content": query_intent})

        logger.info(f"Intent of the query: {query_intent}")
        return query_intent
    

    def post_process_response(self, response, farmer_profile):
        logger.info(f"Post-processing the response...")
        # Replace template tags with the actual farmer details extracted from DB
        response = response.replace("<<Beneficiary Name>>", farmer_profile["Farmer_Name"])
        response = response.replace("<<Name of Officer>>", farmer_profile["OfficerName"])
        response = response.replace("<<Phone Number>>", str(farmer_profile["OfficerMobileNumber"]))
        response = response.replace("<<Office Address>>", farmer_profile["OfficerAddress"])
        response = response.replace("<<Ineligibility Date>>", farmer_profile["Date_Of_Ineligibility"])
        response = response.replace("<<Ineligibility Reason>>", farmer_profile.get("ineligibility_reason", "you don't own any land"))
        response = response.replace("<<Date of Death>>", farmer_profile["Date_of_Death"])
        response = response.replace("<<Missing Mandatory Requirements>>", farmer_profile.get("missing_requirements_reason", "bank details are missing"))
        response = response.replace("<<Account Number>>", farmer_profile["Bank_Account_Number"])
        response = response.replace("<<Bank Name>>", farmer_profile["BankName"])
        response = response.replace("<<Last Installment Credit Date>>", farmer_profile["Bank_CreditDate"])
        response = response.strip()
        return response
    

    def get_query_response(self, query: str, query_intent: str, farmer_profile):
        logger.info(f"Generating query response using templates...")
        logger.info(f"Farmer profile: {farmer_profile}")

        response = "do not know"

        # Get the beneficiary eligibility status
        beneficiary_status = farmer_profile["BeneficiaryStatus"]

        # Some of the query response depends directly on the query intent like Surrender, Gender correction, Aadhar details correction, Farmer Profile correction - for these kind of queries, we do NOT need the reasoning to be checked from DB
        if query_intent in ["Surrender", "Don’t want benefit", "Give up benefit", "Close account"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Surrender"]
        
        elif query_intent in ["Farmer dead, close account", "Beneficiary become dead"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["RJCT"]["Dead"]
        
        elif query_intent in ["Account number is not correct", "Bank account details correction"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Bank account details correction"]

        elif query_intent in ["Bank account not linked with aadhaar", "Bank account not enabled for DBT"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Bank account not linked with aadhaar"]

        elif query_intent in ["Beneficiary rejected by PFMS", "Beneficiary rejected by bank", "Beneficiary rejected by bank or PFMS"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Beneficiary rejected by PFMS or Bank"]
        
        elif query_intent == "Payment credited to wrong bank account":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Payment credited to wrong bank account"]

        elif query_intent in ["Bank account closed, blocked, or frozen", "Bank account frozen", "Bank account blocked", "Bank account closed"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Bank account closed, blocked, or frozen"]
        
        elif query_intent == "Payment status not known":
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Payment status not known"]

        elif query_intent in ["e-KYC correction", "change or update ekyc"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["e-KYC correction"]
        
        elif query_intent in ["Name correction", "Update name as per aadhar", "Wrong name", "Incorrect name"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Name correction"]

        elif query_intent in ["Date of birth correction", "DOB correction"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["DOB correction"]
        
        elif query_intent in ["Gender correction", "Gender not correct", "Change gender", "Update gender", "Gender wrong"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Gender correction"]

        elif query_intent in ["Mobile or contact number correction", "Change or update mobile number", "Change or update contact number", "Wrong mobile or contact number", "Mobile or contact number mistake"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Mobile number correction"]

        elif query_intent in ["Marked as ineligible"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Marked as ineligible"]
        
        elif query_intent in ["Marked as dead", "Marked as deceased"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Marked as dead"]
        
        elif query_intent in ["Marked as inactive"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Marked as inactive"]
        
        elif query_intent in ["Registration rejected"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Registration rejected"]
        
        elif query_intent in ["Land verification pending"]:
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["ACCP"]["Land verification pending"]
        
        else:   # queries that need REASONING from the farmer profile
            # Beneficiary Eligible
            if beneficiary_status == "ACCP":
                # Payment pending at <<district/state/block>> level
                if farmer_profile["BankPaymentStatus"] == "pending":
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Payment pending at <<district/state/block>> level"]

                # Insufficient funds
                elif farmer_profile["PaymentFailureReason"] == "INSUFFICIENT FUNDS":
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Insufficient funds"]

                # Bank account closed, blocked, or frozen
                elif farmer_profile["PaymentFailureReason"] == "A/c Blocked or Frozen":
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Bank account closed, blocked, or frozen"]

                # Bank account closed
                elif farmer_profile["PaymentFailureReason"] == "Account Closed or Transferred":
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Bank account closed"]
                
                # Does not fulfil mandatory requirements
                elif farmer_profile["is_missing_requirements"] == True:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Does not fulfil mandatory requirements"]

                # Marked as stop payment
                # TODO: It's seen that farmer_profile["StopPaymentStatus"] comes as FLOAT whem loading DB data into dataframe. Need to handle properly.
                elif farmer_profile["StopPaymentStatus"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Marked as stop payment"]

                # Name mismatch as per Aadhar and hence required Name correction
                elif farmer_profile["Ekyc_DemoAuth_NameMismatch"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Name correction required"]
                
                # Internal stopped by State Department
                elif farmer_profile["internal_stop_dtm"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Internal stopped by State Department"]

                # Benefit Surrendered
                elif farmer_profile["BenefitSurrender_flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Benefit Surrendered"]

                # Invalid Gender found from DB
                elif farmer_profile["Gender"] not in ["M", "F", "T"]:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Invalid gender"]

                # UID not enabled for DBT
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["UID not enabled for DBT"]

                # Aadhaar Number is not seeded in NPCI
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 2:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Aadhaar Number not seeded in NPCI"]

                # UID disabled for DBT
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 3:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["UID disabled for DBT"]
                
                # UID cancelled by UIDAI
                elif farmer_profile["Reason_NotTransfer2PFMS_Status"] == 4:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["UID cancelled by UIDAI"]
                
                # In case if none of the above conditions are satisfied, give the Default response.
                else:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE["Default response"]

            # Beneficiary Ineligible
            elif beneficiary_status == "RJCT":
                # Institutional Land holder
                if farmer_profile["InEligible_Flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Institutional Land holder"]

                # Former Constitutional Post Holder
                elif farmer_profile["InEligible_Flag"] == 2:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Former Constitutional Post Holder"]

                # Constitutional Position Holder
                elif farmer_profile["InEligible_Flag"] == 3:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Constitutional Position Holder"]

                # Employees of State/Central/Local Bodies/PSU
                elif farmer_profile["InEligible_Flag"] == 4:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Employees of State/Central/Local Bodies/PSU"]

                # Superannuated/Retired Pensioner
                elif farmer_profile["InEligible_Flag"] == 5:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Superannuated/Retired Pensioner"]

                # Registered Professional
                elif farmer_profile["InEligible_Flag"] == 6:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Registered Professional"]

                # NRI
                elif farmer_profile["InEligible_Flag"] == 7:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["NRI"]

                # Beneficiary does not belongs to our state
                elif farmer_profile["InEligible_Flag"] == 8:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Beneficiary does not belongs to our state"]

                # Land Ownership does not stand in his/her name
                elif farmer_profile["InEligible_Flag"] == 9:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Land Ownership does not stand in his/her name"]

                # Head of the family already receives the benefit of the scheme
                elif farmer_profile["InEligible_Flag"] == 10:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Head of the family already receives the benefit of the scheme"]

                # Farmer got land less
                elif farmer_profile["InEligible_Flag"] == 11:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Farmer got land less"]

                # Land use other than agriculture
                elif farmer_profile["InEligible_Flag"] == 12:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Land use other than agriculture"]

                # Untraceable Beneficiary
                elif farmer_profile["InEligible_Flag"] == 13:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Untraceable Beneficiary"]

                # Underage
                elif farmer_profile["InEligible_Flag"] == 16:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Underage"]

                # Land Owner After 01-02-2019
                elif farmer_profile["InEligible_Flag"] == 18:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Land Owner After 01-02-2019"]

                # Marked as dead
                elif farmer_profile["Death_flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Marked as dead"]

                # Income Tax Payee
                elif farmer_profile["IncomeTax_Flag"] == 1:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE[beneficiary_status]["Income Tax Payee"]
            
                # In case if none of the above conditions are satisfied, give the Default response.
                else:
                    response = query_response_template.QUERY_RESPONSE_TEMPLATE["Default response"]
        
        return response
    

    def submit_bot_query(
        self,
        query,
        history,
        # request: gr.Request
    ):
        # logger.info(f"Querying from machine IP: {request.client.host}")
        logger.info(f"Query: {query}")
        history = history + [[query, ""]]
        return history


    def get_bot_response(self,
        history,
        query,
        farmer_profile,
        # request: gr.Request
    ):
        # logger.info(f"Generating response from machine IP: {request.client.host}")
        logger.info(f"Getting response from the chatbot...")

        # Extract the current query from history
        # query = history[-1][0]
        logger.info(f"Query: {query}")
        
        # Detect intent of the query
        query_intent = self.detect_query_intent(query)

        # Get the Query response based on the Farmer profile metadata available from DB
        response = self.get_query_response(query, query_intent, farmer_profile)

        # Use LLM to generate the response
        # NOTE: We're NOT using LLM bcoz we need template based responses as suggested by EY team
        if False:
            if constants_utils.llm_model_type == "fine-tuned":
                input_ids = self.tokenizer(query, return_tensors="pt").input_ids
                result = self.llm.generate(
                    input_ids=input_ids,
                    max_new_tokens=constants_utils.max_new_tokens,
                    temperature=constants_utils.temperature,
                    top_p=constants_utils.top_p,
                    do_sample=constants_utils.do_sample
                )
                result = self.tokenizer.batch_decode(result[:,input_ids.shape[1]+1:-2])
                # result = self.tokenizer.batch_decode(result)
                # import pdb; pdb.set_trace()
                if isinstance(result, list):
                    result = result[0]
                if "### Output: " in result:
                    result = result.split("### Output: ")[-1]
                if "<|endoftext|>" in result:
                    result = result.split("<|endoftext|>")[0]
            
            elif constants_utils.llm_model_type == "gpt-3.5":
                response = openai.ChatCompletion.create(
                    model=constants_utils.LLM_GPT_MODEL_NAME, messages=history
                ).choices[0].message.content
            
            elif constants_utils.llm_model_type == "falcon-original":
                content = self.get_context_from_db(query)
                llm_chain = self.get_llm_chain()
                response = llm_chain.run(query)
        
        if "do not know" in response.lower() or "don't know" in response.lower():
            response = query_response_template.QUERY_RESPONSE_TEMPLATE["Default response"]
        
        # Post process the answer
        response = self.post_process_response(response, farmer_profile)

        return response, history
