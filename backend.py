
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from dotenv import load_dotenv
from pathlib import Path

import os

from sahulat_core import SahulatAgent, transcribe_audio, speak_text
from database import init_db, save_conversation, get_history, get_tickets

load_dotenv()

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

agent = SahulatAgent(DATA_DIR)
init_db()

app = FastAPI(
    title="Sahulat AI Support Agent",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    customer_id: Optional[str] = None
    language: Optional[str] = None


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "Sahulat AI"
    }


@app.post("/chat")
def chat(payload: ChatRequest):
    try:
        result = agent.handle(
            payload.message.strip(),
            payload.customer_id,
            payload.language
        )

        save_conversation(
            payload.message,
            result["response"],
            result.get("tools", [])
        )

        return result

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Request failed: {exc}"
        )


@app.post("/voice")
async def voice(
    audio: UploadFile = File(...),
    language: str = Form("English")
):
    if not audio.filename:
        raise HTTPException(
            status_code=400,
            detail="Audio file is missing."
        )

    if language not in ["English", "Urdu", "Roman Urdu"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported interface language."
        )

    content = await audio.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Audio recording is empty."
        )

    try:
        transcript = transcribe_audio(
            content,
            audio.filename,
            language
        )

        return {
            "transcript": transcript,
            "language": language,
            "confirmation_required": True,
            "message": "Please review and confirm this transcript before sending."
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Voice transcription failed: {exc}"
        )


@app.get("/tickets")
def tickets():
    return {
        "tickets": get_tickets()
    }


@app.get("/history")
def history(limit: int = 50):
    return {
        "history": get_history(limit)
    }
