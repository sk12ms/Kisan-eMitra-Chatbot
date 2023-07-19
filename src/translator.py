import os
import src.constants as constants_utils
from googletrans import Translator
import openai
from transformers import WhisperProcessor, WhisperForConditionalGeneration
from pydub import AudioSegment
import boto3
polly = boto3.client('polly', region_name=constants_utils.REGION_NAME)

import logging
logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)


class TRANSLATOR:
    def __init__(self):
        pass


    def get_indic_google_translate(self, text, language="Hindi"):
        # Init the Google API translator
        translator = Translator()
        translations = translator.translate(
            text, dest=constants_utils.INDIC_LANGUAGES.get(language, "en")
        )
        return str(translations.text)


    def get_asr_output(self, audio_file, language):
        """
        Converts speech to text
        """
        logger.info(f"audio_file: {audio_file}")
        
        audio = AudioSegment.from_file(audio_file)
        audio_export_filepath = os.path.join(constants_utils.audio_response_output_filepath, "temp.wav")
        audio.export(audio_export_filepath, format="wav")
        file = open(audio_export_filepath, "rb")
        
        if language == "English":
            transcription = openai.Audio.translate(
                constants_utils.LLM_VOICE_MODEL_NAME,
                file,
                language=constants_utils.INDIC_LANGUAGES.get(language, "en")
            ).text
        else:
            # Call transcribe method for non-English language
            transcription = openai.Audio.transcribe(
                constants_utils.LLM_VOICE_MODEL_NAME,
                file,
                language=constants_utils.INDIC_LANGUAGES.get(language, "en")
            ).text
        
        logger.info(f"Transcription in {language} is: {transcription}")
        return transcription
    

    def text_to_speech(self, audio_file, history, language='English', polly=polly):
        """
        Converts text to speech
        """
        logger.info(f"Converting Text-to-Speech into {language}...")
        logger.info(f"audio_file: {audio_file}")

        response = history[-1][1]
        synthesis_request = {
            'Engine': 'standard',
            'Text': response,
            'VoiceId': 'Aditi',
            'OutputFormat': 'mp3',
            'LanguageCode': constants_utils.TEXT_TO_SPEECH_INDIC_LANGUAGES.get(language, "en-IN")
        }

        response = polly.synthesize_speech(**synthesis_request)
        audio_stream = response['AudioStream']

        filename = audio_file.split('/')[-2]
        if not os.path.exists(constants_utils.audio_response_output_filepath):
            os.makedirs(constants_utils.audio_response_output_filepath)
        audio_output_filepath = f"{os.path.join(constants_utils.audio_response_output_filepath, filename)}.mp3"
        with open(audio_output_filepath, 'wb') as f:
            f.write(audio_stream.read())
        
        return audio_output_filepath
