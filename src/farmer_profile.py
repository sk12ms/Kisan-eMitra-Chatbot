import base64
import json
import random
import string

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

import src.constants as constants_utils


class FARMER_PROFILE:
    def __init__(self) -> None:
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
