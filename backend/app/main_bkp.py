from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.chains import summarize

app = FastAPI(title="Voice Notes AI")


class NoteIn(BaseModel):
    text: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/summarize")
async def summarize_note(note: NoteIn):
    try:
        return {"summary": await summarize(note.text)}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
