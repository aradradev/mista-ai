from core.config import LANG_MODELS_MAP
from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import FileResponse
from langdetect import detect
import torch
import tempfile
import scipy.io.wavfile
app = APIRouter()

@app.post("/speak")
async def text_to_speech(text: str = Form(...)):

    """
    Convert text to speech using a MMS-TTS Transformers model.
    - `text`: the text to speak
    - `lang`: optional language code (en, fr, es). If not provided, detection is attempted.
    """

    try:

        lang = None
        if not lang:
            lang = detect(text)
        if lang not in LANG_MODELS_MAP:
            lang = "en"
        
        tts_model, tts_tokenizer = get_tts_model(lang)
    
        inputs = tts_tokenizer(text, return_tensors="pt")

        with torch.no_grad():
            waveform = tts_model(**inputs).waveform



        waveform_int16 = (waveform.squeeze().numpy() * 32767).astype("int16")
        # waveform_int16 = np.int16(waveform.numpy() * 32767)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav", mode="wb") as tmp_audio:
            scipy.io.wavfile.write(tmp_audio.name, rate=tts_model.config.sampling_rate, data=waveform_int16)

            tmp_path=tmp_audio.name

        return FileResponse(tmp_path, media_type="audio/wav", filename="output.wav")

    except Exception as e:
        print("TTS Error:", str(e))
        raise HTTPException(status_code=500, detail=f"Error in text-to-speech: {str(e)}")