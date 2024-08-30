import os
import warnings

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader

import src.constants as constants_utils
import src.pm_kisan as pm_kisan
import src.router as router

# Load environment variables from .env file
load_dotenv()

os.environ["CURL_CA_BUNDLE"] = ""
warnings.filterwarnings("ignore")

origins = ["*"]
api_keys = os.environ.get("API_KEYS")
if api_keys:
    api_key_list = api_keys.split(",")
else:
    print("API_KEYS environment variable not found.")
api_key_header = APIKeyHeader(name="X-API-Key")
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

user_id = 1
pm_kisan_obj = pm_kisan.PM_KISAN()
router_obj = router.Router()


def get_api_key(api_key_header: str = Security(api_key_header)) -> str:
    if api_key_header in api_keys:
        return api_key_header
    raise HTTPException(
        status_code=401,
        detail="Invalid or missing API Key.",
    )


@app.get("/get_greeting_message")
def get_greeting_message():
    return pm_kisan_obj.get_greeting_message()


@app.get("/get_most_frequent_queries")
def get_most_frequent_queries():
    return pm_kisan_obj.get_most_frequent_queries()


@app.get("/get_faqs")
def get_faqs():
    return pm_kisan_obj.get_faqs()


@app.get("/get_bot_response")
def get_bot_response(
    query,
    user_id=user_id,
    session_id=constants_utils.SESSION_ID,
    language="English",
    scheme_name="PM Kisan",
    api_key: str = Security(get_api_key),
):
    return router_obj.get_bot_response(
        query=query,
        user_id=user_id,
        session_id=session_id,
        scheme_name=scheme_name,
        language=language,
    )


@app.get("/upvote_response")
def upvote_response():
    return pm_kisan_obj.response_feedback("Upvote answer")


@app.get("/downvote_response")
def downvote_response():
    return pm_kisan_obj.response_feedback("Downvote answer")


@app.get("/harmful_unethical_response")
def harmful_unethical_response():
    return pm_kisan_obj.response_feedback("Harmful or Unethical answer")
