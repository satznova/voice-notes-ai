# Voice Notes AI

FastAPI backend (Gemini), Streamlit frontend.

```
backend/app/fast_api.py             API routes (/health, /summaries, /transcribe, /transcribe_formatted)
backend/llm/text_summarise/         Gemini text summarisation (service, prompts, schema)
backend/llm/speech_to_text/         Gemini audio transcription (service, prompts, schema)
backend/tests/                      pytest
frontend/app.py                     Streamlit UI: record mic audio, show formatted result (calls the API over HTTP)
frontend/cli/record.py              Record mic audio to a WAV file (command line)
```

## Run the backend
First time only (from the repo root):
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env      # set LLM_API_KEY_GEMINI (and LLM_MODEL if you want another model)
```
Start the server (run from `backend/`, imports resolve relative to it):
```
cd backend
uvicorn app.fast_api:app --reload     # http://localhost:8000/docs
```
- From the repo root instead: `uvicorn app.fast_api:app --app-dir backend --reload`
- Different port: add `--port 8001`

The server starts even if `.env` is missing; `/summaries` and `/transcribe` return 503 until the keys are set.

## Try the endpoints
```
curl http://localhost:8000/health
curl -X POST http://localhost:8000/summaries -H "Content-Type: application/json" -d '{"text": "Long text to summarise"}'
curl -X POST http://localhost:8000/transcribe -F "audio=@audio/note.wav"
curl -X POST http://localhost:8000/transcribe_formatted -F "audio=@audio/note.wav"
```

## Run the frontend (Streamlit)
Start the backend first, then in a second terminal (from the repo root):
```
source .venv/bin/activate
pip install -r frontend/requirements.txt    # first time only
streamlit run frontend/app.py               # http://localhost:8501
```
- Record a note with the mic widget, click **Transcribe**; shows summary, name and place.
- Backend on another host/port: `API_URL=http://localhost:8001 streamlit run frontend/app.py`
- Allow microphone access for `localhost` in the browser when prompted.

## Record audio from the command line
```
.venv/bin/pip install sounddevice
mkdir -p audio
.venv/bin/python frontend/cli/record.py 5 audio/note.wav    # 5 seconds
```
On macOS, allow the terminal under System Settings > Privacy & Security > Microphone.

## Later (add when needed)
- **Split code up:** once `fast_api.py` grows, move routes to `api/`, models to `schemas/`.
- **Structured output:** have the LLM return title / summary / action items as a Pydantic model.
- **Persistence:** save notes to SQLite, later Postgres.
- **Config/logging:** CORS settings, structured logging, per-environment config.
- **Linting/formatting:** add `ruff` (config in `pyproject.toml`).
- **Docker:** a Dockerfile per service + `docker-compose.yml` for local runs.
- **CI:** GitHub Actions running lint + tests on every push.
- **Cloud deploy:** push images to a registry, deploy, keep secrets in a secret manager, add `/health` probes.
- **Hardening:** auth, rate limiting, error handling, monitoring.
