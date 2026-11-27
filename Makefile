install:
	python3 -m venv .venv
	.venv/bin/pip install -r backend/requirements.txt -r frontend/requirements.txt

backend:
	cd backend && ../.venv/bin/uvicorn app.main:app --reload

frontend:
	cd frontend && ../.venv/bin/streamlit run app.py

test:
	cd backend && ../.venv/bin/python -m pytest

.PHONY: install backend frontend test

