from fastapi import APIRouter, UploadFile, File, HTTPException
from services.asr_service import transcribe_audio_file
import tempfile

router = APIRouter(prefix="/ai", tags=["AI Transcription"])

@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """
    Transcribes audio into text using Whisper.
    """
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".m4a") as tmp:
            tmp.write(await file.read())
            audio_path = tmp.name

        text = transcribe_audio_file(audio_path)
        return {"transcript": text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"transcribe_audio error: {str(e)}")
