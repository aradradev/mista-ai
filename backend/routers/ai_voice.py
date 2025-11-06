from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse
from typing import Optional
import tempfile, torch, scipy.io.wavfile
from langdetect import detect
from huggingface_hub import InferenceClient
from core.config import HF_API_KEY, HF_MODEL, SYSTEM_PROMPT, LANG_MODELS_MAP
from services.asr_service import transcribe_audio_file
from services.tts_service import get_tts_model
from services.emotion_service import detect_emotion_from_text, add_emotional_tone
import re

router = APIRouter(prefix="/ai", tags=["AI Voice Chat"])

@router.post("/voice-chat")
async def ai_voice_chat(
    prompt: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None)
):
    """
    - If `file` is provided: transcribe -> send to LLM -> return TTS WAV.
    - If `prompt` is provided: send to LLM -> return text response.
    - If both are provided, `prompt` takes precedence.
    """
    try:
        input_was_voice = False
        client = InferenceClient(api_key=HF_API_KEY)
        asr_client = InferenceClient(api_key=HF_API_KEY, provider="fal-ai")

        # --- Transcription if audio ---
        if file:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".m4a") as tmp:
                tmp.write(await file.read())
                audio_path = tmp.name

            # Whisper auto-detects language
            result = asr_client.automatic_speech_recognition(
                audio=audio_path,
                model="openai/whisper-large-v3"
            )

            text = result.get("text", "") if isinstance(result, dict) else str(result)
            if not text:
                raise ValueError("Transcription failed or empty.")
            input_was_voice = True
            print(f"🗣️ Transcribed text: {text}")

        # --- Use prompt if provided ---
        elif prompt:
            text = prompt.strip()
        else:
            raise HTTPException(status_code=400, detail="Provide either 'prompt' or 'file'.")

        # --- Detect language ---
        try:
            detected_lang = detect(text).split("-")[0].lower()
        except Exception:
            detected_lang = "en"

        if detected_lang not in LANG_MODELS_MAP:
            print(f"Unsupported language '{detected_lang}', defaulting to English for TTS.")
            detected_lang = "en"
        else:
            print(f"Detected language for TTS: {detected_lang}")

        # --- Generate AI response ---
        completion = client.chat_completion(
            model=HF_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text}
            ],
            max_tokens=250
        )

        ai_response = completion.choices[0].message.get("content", "").strip() \
            if hasattr(completion, "choices") and len(completion.choices) > 0 else str(completion)

        # --- TTS if voice input ---
        if input_was_voice:

            combined_emotion = f"{text} {ai_response}"
            detected_emotion = detect_emotion_from_text(combined_emotion)

            print(f"Detected emotion: {detected_emotion}")

            ai_response = add_emotional_tone(ai_response, detected_emotion)

            ai_response = re.sub(r"\s+", " ", ai_response).strip()
            ai_response = ai_response.replace("\n", " ").replace(",", ", ...").replace(".", ". ").replace("!", "! ").replace("?", "? ").replace("...", "... ").replace(":", ": ").replace("  ", " ")

            tts_model, tts_tokenizer = get_tts_model(detected_lang)
            inputs = tts_tokenizer(ai_response, return_tensors="pt")

            with torch.no_grad():
                waveform = tts_model(**inputs).waveform

            waveform_int16 = (waveform.squeeze().numpy() * 32767).astype("int16")
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav", mode="wb") as tmp_audio:
                scipy.io.wavfile.write(tmp_audio.name, rate=tts_model.config.sampling_rate, data=waveform_int16)
                wav_path = tmp_audio.name

            return FileResponse(wav_path, media_type="audio/wav", filename="ai_response.wav")

        return {"response": ai_response, "language": detected_lang}

    except Exception as e:
        print("ai_voice_chat error:", repr(e))
        raise HTTPException(status_code=500, detail=f"ai_voice_chat error: {str(e)}")


