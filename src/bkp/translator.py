import src.constants as constants_utils
from googletrans import Translator


class TRANSLATOR:
    def __init__(self):
        pass


    def get_indic_google_translate(self, text, language="Hindi"):
        # Init the Google API translator
        translator = Translator()
        translations = translator.translate(
            text, dest=constants_utils.INDIC_LANGUAGE.get(language, "en")
        )
        return str(translations.text)
