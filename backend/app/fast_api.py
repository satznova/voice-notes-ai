from fastapi import FastAPI
from pydantic import BaseModel

from llm import generate

app = FastAPI(title="Voice Notes AI API")


class ChatRequest(BaseModel):
    prompt: str


class ChatResponse(BaseModel):
    response: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    return ChatResponse(response=generate(req.prompt))
