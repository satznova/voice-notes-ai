import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

# Streamlit re-runs this whole script top to bottom on every user interaction.
st.title("Voice Notes AI")
audio = st.audio_input("Record a voice note")  # browser microphone -> WAV file-like object (None until recorded)

# st.button returns True only on the run triggered by the click; disabled until audio exists.
if st.button("Transcribe", disabled=audio is None):
    try:
        with st.spinner("Processing..."):  # shows a spinner while the block runs
            # Multipart upload: "audio" must match the parameter name in the FastAPI endpoint.
            # Tuple = (filename, bytes, content type).
            resp = httpx.post(
                f"{API_URL}/transcribe_formatted",
                files={"audio": ("note.wav", audio.getvalue(), audio.type or "audio/wav")},
                timeout=60,  # LLM calls are slow; httpx default (5s) would time out
            )
            resp.raise_for_status()  # raises on 4xx/5xx (e.g. 503 missing API key, 502 LLM failed)
        result = resp.json()  # dict matching the backend's FormattedSummaryResponse
        st.subheader("Summary")
        st.write(result["summary"])
        # name/place are optional (may be null) -> `or '-'` shows a dash instead of "None".
        st.write(f"**Name:** {result.get('name') or '-'}")
        st.write(f"**Place:** {result.get('place') or '-'}")
    except httpx.HTTPError as exc:  # covers connection errors, timeouts, and raise_for_status
        st.error(f"API request failed: {exc}")
