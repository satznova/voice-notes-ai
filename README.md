# Voice Notes AI

FastAPI + LangChain backend, Streamlit frontend.

```
backend/app/main.py      API routes (/health, /summarize)
backend/app/chains.py    LangChain prompt + LLM call
backend/app/config.py    Settings from env / .env
backend/tests/           pytest
frontend/app.py          Streamlit UI (calls the API over HTTP)
```

## Run
```
cp .env.example .env      # set LLM_API_KEY
make install
make backend              # http://localhost:8000/docs
make frontend             # http://localhost:8501
make test
```

## Later (add when needed)
- **Split code up:** once `main.py` grows, move routes to `api/`, models to `schemas/`, LLM code to `services/`.
- **Audio input:** upload endpoint + speech-to-text, then feed the transcript to the chain.
- **Structured output:** have the LLM return title / summary / action items as a Pydantic model.
- **Persistence:** save notes to SQLite, later Postgres.
- **Config/logging:** CORS settings, structured logging, per-environment config.
- **Linting/formatting:** add `ruff` (config in `pyproject.toml`).
- **Docker:** a Dockerfile per service + `docker-compose.yml` for local runs.
- **CI:** GitHub Actions running lint + tests on every push.
- **Cloud deploy:** push images to a registry, deploy, keep secrets in a secret manager, add `/health` probes.
- **Hardening:** auth, rate limiting, error handling, monitoring.
