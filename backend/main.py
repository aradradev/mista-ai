
# ------------------------
# FastAPI App Setup
# ------------------------


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.ai_chat import router as chat_router
from routers.ai_transcribe import router as transcribe_router
from routers.ai_voice import router as voice_router
app = FastAPI(title="Mista AI Backend")

# Allow CORS for dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(transcribe_router)
app.include_router(voice_router)


# ------------------------
# Routes
# ------------------------
@app.get("/health")
async def health_check():
    """Simple health check"""
    return {"status": "ok"}