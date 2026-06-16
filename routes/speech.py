from fastapi import APIRouter, UploadFile, File, Header, HTTPException
import whisper
import os
import tempfile
import asyncio
from functools import partial
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

API_KEY = os.getenv("API_KEY")

# Load Whisper model once at startup — not per request
# This avoids reloading the model on every audio upload (slow + memory-intensive)
model = whisper.load_model("base")

def _transcribe(path: str):
    """Blocking transcription call — runs in a thread via run_in_executor."""
    return model.transcribe(path)

@router.post("/speech-to-text")
async def speech_to_text(
    file: UploadFile = File(...),
    x_api_key: str = Header(None)
):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    # Save uploaded audio to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        # Run blocking Whisper transcription in a thread pool
        # so it doesn't block the async event loop
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, partial(_transcribe, tmp_path))
    finally:
        os.remove(tmp_path)

    return {
        "text": result["text"],
        "language": result["language"]
    }
