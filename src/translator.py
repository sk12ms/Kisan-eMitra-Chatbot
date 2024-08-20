import os
from pathlib import Path

import boto3
import openai
import requests
from googletrans import Translator
from pydub import AudioSegment

import src.constants as constants_utils
from src.logger_utils import logger
from src.utils import timing

polly = boto3.client("polly", region_name=constants_utils.REGION_NAME)
logger = logger.getLogger(__name__)


class TRANSLATOR:
    def __init__(self):
        pass

    @timing
    def get_indic_google_translate(
        self,
        text,
        source_language=constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
        target_language="Hindi",
    ):
        text = text.strip()

        if len(text) == 0:
            logger.warning("Empty text!")
            return constants_utils.ERROR_CODES["LANGUAGE_TRANSLATION_EMPTY_TEXT_ERROR"][
                1
            ]

        logger.info(
            f"Source language: {source_language}, Target language: {target_language}"
        )
        logger.info(f"Text to translate: {text}")
        translated_text = text

        try:
            if constants_utils.DEFAULT_LANGUAGE_TRANSLATION_LIBRARY == "IndicTrans2":
                # Prepare the input data
                data = {
                    "data": [
                        text,
                        # Source language
                        constants_utils.INDIC_LANGUAGES.get(
                            source_language,
                            constants_utils.DEFAULT_QUERY_INPUT_LANGUAGE,
                        ).get(
                            constants_utils.DEFAULT_LANGUAGE_TRANSLATION_LIBRARY,
                            "eng_Latn",
                        ),
                        # Target language
                        constants_utils.INDIC_LANGUAGES.get(
                            target_language, source_language
                        ).get(
                            constants_utils.DEFAULT_LANGUAGE_TRANSLATION_LIBRARY,
                            "eng_Latn",
                        ),
                    ],
                    "fn_index": 0,
                }
                # Call IndicTrans2 (Bhashini) API hosted on TF
                response = requests.post(
                    constants_utils.INDICTRANS2_API_ENDPOINT, json=data
                )
                if response.status_code == 200:
                    logger.info(f"Success: {response.json()}")
                    translated_text = response.json()["data"][0]
                else:
                    logger.error(f"Error: {response.status_code}: {response.text}")

            elif constants_utils.DEFAULT_LANGUAGE_TRANSLATION_LIBRARY == "GoogleTrans":
                # Init the Google API translator
                translator = Translator()
                translations = translator.translate(
                    text,
                    dest=constants_utils.INDIC_LANGUAGES.get(
                        target_language, source_language
                    ).get(constants_utils.DEFAULT_LANGUAGE_TRANSLATION_LIBRARY, "en"),
                )
                translated_text = str(translations.text)
        except Exception as e:
            logger.error(
                f"Error in translating text from {source_language} to {target_language}: {e}"
            )
            logger.warning("Returning text as-it-is in its original form.")
            pass

        logger.info(f"Translated text in {target_language} is: {translated_text}")
        return translated_text

    def get_asr_output(self, audio_file, language):
        """
        Converts speech to text
        """
        logger.info(f"audio_file: {audio_file}")

        audio = AudioSegment.from_file(audio_file)
        audio_export_filepath = os.path.join(
            constants_utils.audio_response_output_filepath, "temp.wav"
        )
        audio.export(audio_export_filepath, format="wav")
        file = open(audio_export_filepath, "rb")

        if language == "English":
            transcription = openai.Audio.translate(
                constants_utils.LLM_VOICE_MODEL_NAME,
                file,
                language=constants_utils.INDIC_LANGUAGES.get(language, "en"),
            ).text
        else:
            # Call transcribe method for non-English language
            transcription = openai.Audio.transcribe(
                constants_utils.LLM_VOICE_MODEL_NAME,
                file,
                language=constants_utils.INDIC_LANGUAGES.get(language, "en"),
            ).text

        logger.info(f"Transcription in {language} is: {transcription}")
        return transcription

    def _post_process_response_from_chatbot(self, response):
        # response = "Dear <<Beneficiary Name>>, you can surrender your PM Kisan benefit by visiting https://pmkisan.gov.in/pmkisanbenefitsurrender.aspx. For information regarding the PM Kisan scheme and exclusion criteria, please visit https://pmkisan.gov.in/."
        if "<a href=" in response:
            pre_text = response.split('"_blank">')[0].split("<a href=")[0]
            # url = re.search("(?P<url>https?://[^\s]+)", response).group("url")    # can find only 1 (first occurance) URL from text
            # urls = re.findall("(?P<url>https?://[^\s]+)", response)      # can find multiple URLs from text
            url = response.split('"_blank">')[-1].split("</a>")[0]
            post_text = response.split("</a>")[-1]
            return pre_text + url + post_text
        else:
            return response

    def text_to_speech(
        self, audio_file, response, language="English", backend=False, polly=polly
    ):
        """
        Converts text to speech
        """
        logger.info(f"Converting Text-to-Speech into {language}...")
        logger.info(f"audio_file: {audio_file}")

        response = self._post_process_response_from_chatbot(response)
        logger.info(f"Response input to TTS model: {response}")

        synthesis_request = {
            "Engine": "standard",
            "Text": response,
            "VoiceId": "Aditi",
            "OutputFormat": "mp3",
            "LanguageCode": constants_utils.TEXT_TO_SPEECH_INDIC_LANGUAGES.get(
                language, "en-IN"
            ),
        }

        response = polly.synthesize_speech(**synthesis_request)
        audio_stream = response["AudioStream"]

        if backend:
            filename = Path(audio_file).stem
        else:
            filename = audio_file.split("/")[-2]
        if not os.path.exists(constants_utils.audio_response_output_filepath):
            os.makedirs(constants_utils.audio_response_output_filepath)

        audio_output_filepath = f"{os.path.join(constants_utils.audio_response_output_filepath, filename)}.mp3"
        with open(audio_output_filepath, "wb") as f:
            f.write(audio_stream.read())

        return audio_output_filepath
