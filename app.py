"""Minimal echo agent used to test what Agent Manager reports during build and deployment.

It calls no LLM. It contains, on purpose, a fake credential (config.py) and an
outdated dependency with public CVEs (requirements.txt), to see whether the
platform flags them.
"""
from fastapi import FastAPI
from pydantic import BaseModel

import config  # noqa: F401  (imported so the fake credential is part of the running code)

app = FastAPI(title="AMP audit test agent")


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    response: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    return ChatResponse(response=f"echo: {req.message}")
