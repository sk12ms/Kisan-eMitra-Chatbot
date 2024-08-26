import os
import warnings

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Security, UploadFile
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

user_id = constants_utils.USER_ID
pm_kisan_obj = pm_kisan.PM_KISAN(user_id)
router_obj = router.Router()


def get_api_key(api_key_header: str = Security(api_key_header)) -> str:
    if api_key_header in api_keys:
        return api_key_header
    raise HTTPException(
        status_code=401,
        detail="Invalid or missing API Key.",
    )


@app.get("/get_greeting_message")
def get_greeting_message(user_id: int = user_id):
    # Get farmer profile of the given user_id
    pm_kisan_obj.user_id = user_id
    pm_kisan_obj.get_farmer_profile(source="db", format="dict")
    return pm_kisan_obj.get_greeting_message()


@app.get("/get_most_frequent_queries")
def get_most_frequent_queries(language="English"):
    return pm_kisan_obj.get_most_frequent_queries(language)


@app.get("/get_faqs")
def get_faqs(language="English"):
    return pm_kisan_obj.get_faqs(language)


@app.get("/detect_query_intent")
def detect_query_intent(
    query,
    user_id=user_id,
    language="English",
    scheme_name="PM Kisan",
    api_key: str = Security(get_api_key),
):
    return pm_kisan_obj.detect_query_intent(
        query,
        user_id,
        language,
        scheme_name,
    )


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


@app.get("/get_languages")
def get_languages():
    return list(constants_utils.INDIC_LANGUAGES.keys())


@app.get("/get_translation")
def get_translation(text: str, language: str = "Hindi"):
    return pm_kisan_obj.get_indic_google_translate(text=text, target_language=language)


@app.get("/text_to_speech")
def text_to_speech(user_audio, query, language="English"):
    try:
        return pm_kisan_obj.text_to_speech(user_audio, query, language, backend=True)
    except (AttributeError, Exception):
        return "We are not able to convert the response back into the audio format. Please try again later!"


@app.get("/get_asr_output_local")
def get_asr_output_local(audio_file: str, language: str = "English"):
    try:
        return pm_kisan_obj.get_asr_output(audio_file, language)
    except (AttributeError, Exception):
        return "Please provide a valid audio file. Please speak your query again."


@app.post("/get_asr_output")
def get_asr_output(audio_file: UploadFile, language: str = "English"):
    try:
        if not os.path.exists(constants_utils.TEXT_TO_SPEECH_AUDIO_PATH):
            os.mkdir(constants_utils.TEXT_TO_SPEECH_AUDIO_PATH)

        destination_path = os.path.join(
            constants_utils.TEXT_TO_SPEECH_AUDIO_PATH, audio_file.filename
        )
        try:
            contents = audio_file.file.read()
            with open(destination_path, "wb") as f:
                f.write(contents)
        except Exception:
            return f"There was an error uploading the file {audio_file.filename}"
        finally:
            audio_file.file.close()

        return pm_kisan_obj.get_asr_output(destination_path, language)
    except (AttributeError, Exception):
        return "Please provide a valid audio file. Please speak your query again."
