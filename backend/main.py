import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from openai import AsyncOpenAI

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="JARVIS X API", version="0.1.0")

origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    language: str = Field(default="auto", max_length=16)

@app.get("/api/health")
async def health():
    return {"ok": True, "app": "JARVIS X", "ai_configured": bool(os.getenv("OPENAI_API_KEY"))}

@app.post("/api/chat")
async def chat(payload: ChatRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="AI is not configured. Add OPENAI_API_KEY to server environment.")
    client = AsyncOpenAI(api_key=api_key)
    try:
        response = await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": "You are JARVIS X, a helpful bilingual assistant. Reply in the user's language, especially Bangla or English. Never claim an action was completed unless a connected tool confirms it."},
                {"role": "user", "content": payload.message},
            ],
            temperature=0.6,
        )
        return {"reply": response.choices[0].message.content or ""}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI provider error: {type(exc).__name__}")

@app.get("/")
async def home():
    return FileResponse(ROOT / "web" / "index.html")

app.mount("/assets", StaticFiles(directory=ROOT / "web" / "assets"), name="assets")
