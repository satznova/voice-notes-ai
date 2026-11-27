import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.title("Voice Notes AI")
text = st.text_area("Paste your transcribed note", height=200)

if st.button("Summarize", disabled=not text.strip()):
    try:
        resp = httpx.post(f"{API_URL}/summarize", json={"text": text}, timeout=60)
        resp.raise_for_status()
        st.markdown(resp.json()["summary"])
    except httpx.HTTPError as exc:
        st.error(f"API request failed: {exc}")
