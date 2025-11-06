import os
from dotenv import load_dotenv

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL = os.getenv("HF_MODEL", "meta-llama/Llama-3.1-8B-Instruct")

SYSTEM_PROMPT = (
    "You are a friendly AI tutor for students. "
    "Explain concepts step by step and provide examples. "
    "Be patient and encouraging."
)

LANG_MODELS_MAP = {
    "en": "facebook/mms-tts-eng",
    "fr": "facebook/mms-tts-fra",
    "es": "facebook/mms-tts-spa",
    "de": "facebook/mms-tts-deu",
    "it": "facebook/mms-tts-ita",
    "zh": "facebook/mms-tts-zho",
    "ja": "facebook/mms-tts-jpn",
    "ko": "facebook/mms-tts-kor",
    "ru": "facebook/mms-tts-rus",
    "pt": "facebook/mms-tts-por",
}
