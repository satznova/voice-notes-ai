from fastapi import FastAPI, File, HTTPException, UploadFile

from llm.text_summarise.schema import SummaryRequest, SummaryResponse
from llm.text_summarise.service import summarise_text
from llm.speech_to_text.service import process_audio

app = FastAPI(title="Voice Notes AI API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/summaries", response_model=SummaryResponse)
def summarise(req: SummaryRequest):
    try:
        summary = summarise_text(f"Summarise the below text in 1 line:\n\n{req.text}")
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    if summary is None:
        raise HTTPException(status_code=502, detail="Summarisation failed")
    return SummaryResponse(summary=summary)


@app.post("/transcribe", response_model=SummaryResponse)
def transcribe(audio: UploadFile = File(...)):
    # Plain `def` (not async): FastAPI runs it in a threadpool, so the blocking Gemini call doesn't stall the server.
    data = audio.file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty audio file")
    try:
        result = process_audio(data, mime_type=audio.content_type or "audio/wav")
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    if result is None:
        raise HTTPException(status_code=502, detail="Transcription failed")
    return SummaryResponse(summary=result)
