import tempfile
from huggingface_hub import InferenceClient
from core.config import HF_API_KEY

asr_client = InferenceClient(api_key=HF_API_KEY, provider="fal-ai")

def transcribe_audio_file(file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".m4a") as tmp:
        tmp.write(file)
        tmp_path = tmp.name

    result = asr_client.automatic_speech_recognition(
        audio=tmp_path,
        model="openai/whisper-large-v3"
    )

    return result.get("text", "") if isinstance(result, dict) else str(result)
