from fastapi import FastAPI, HTTPException

from llm.text_summarise.schema import SummaryRequest, SummaryResponse
from llm.text_summarise.service import summarise_text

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
