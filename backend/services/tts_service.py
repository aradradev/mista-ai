import tempfile
import torch
import scipy.io.wavfile
from transformers import VitsModel, AutoTokenizer
from fastapi.responses import FileResponse
from langdetect import detect
from core.config import LANG_MODELS_MAP

TTS_MODELS = {}

def get_tts_model(lang: str):
    if lang not in LANG_MODELS_MAP:
        lang = "en"

    if lang not in TTS_MODELS:
        model_name = LANG_MODELS_MAP[lang]
        tts_model = VitsModel.from_pretrained(model_name)
        tts_tokenizer = AutoTokenizer.from_pretrained(model_name)
        tts_model.eval()
        TTS_MODELS[lang] = (tts_model, tts_tokenizer)

    return TTS_MODELS[lang]


def text_to_speech(text: str):
    try:
        lang = detect(text)
    except:
        lang = "en"

    tts_model, tts_tokenizer = get_tts_model(lang)
    inputs = tts_tokenizer(text, return_tensors="pt")

    with torch.no_grad():
        waveform = tts_model(**inputs).waveform

    waveform_int16 = (waveform.squeeze().numpy() * 32767).astype("int16")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav", mode="wb") as tmp_audio:
        scipy.io.wavfile.write(tmp_audio.name, rate=tts_model.config.sampling_rate, data=waveform_int16)
        tmp_path = tmp_audio.name

    return FileResponse(tmp_path, media_type="audio/wav", filename="output.wav")
