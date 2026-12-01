import os
import sys
from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from google.genai import types

from .prompts import TRANSCRIBE_FORMATTED_INSTRUCTION, TRANSCRIBE_SPEECH_INSTRUCTION
from .schema import FormattedSummaryResponse


load_dotenv()  # reads LLM_API_KEY_GEMINI and LLM_MODEL from .env

TIMEOUT_SECONDS = 30

# Client is created lazily so a missing .env doesn't kill uvicorn at import time.
# lru_cache: builds the client once and reuses it on later calls.
@lru_cache(maxsize=1)
def get_client() -> genai.Client:
    api_key = os.getenv("LLM_API_KEY_GEMINI")
    if not api_key or not os.getenv("LLM_MODEL"):
        raise RuntimeError("Missing LLM_API_KEY_GEMINI or LLM_MODEL in .env")
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000),  # milliseconds
    )


def process_audio(audio: bytes, mime_type: str = "audio/wav", instruction: str = TRANSCRIBE_SPEECH_INSTRUCTION) -> str | None:
    """Sends audio bytes + instruction to Gemini. Returns None on failure."""
    client = get_client()  # raises RuntimeError if config is missing
    try:
        response = client.models.generate_content(
            model=os.getenv("LLM_MODEL"),
            contents=[types.Part.from_bytes(data=audio, mime_type=mime_type), instruction],
        )
        return response.text or None
    except Exception as e:
        print(f"ERROR: Gemini audio call failed: {e}")
        return None

def process_audio_formatted(audio: bytes, mime_type: str = "audio/wav", instruction: str = TRANSCRIBE_FORMATTED_INSTRUCTION) -> FormattedSummaryResponse | None:
    """Sends audio + instruction to Gemini constrained to FormattedSummaryResponse. Returns None on failure."""
    client = get_client()  # raises RuntimeError if config is missing
    try:
        response = client.models.generate_content(
            model=os.getenv("LLM_MODEL"),
            contents=[types.Part.from_bytes(data=audio, mime_type=mime_type), instruction],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=FormattedSummaryResponse,
            ),
        )
        # .parsed is the validated Pydantic object (None if the output didn't match).
        return response.parsed if isinstance(response.parsed, FormattedSummaryResponse) else None
    except Exception as e:
        print(f"ERROR: Gemini formatted audio call failed: {e}")
        return None


if __name__ == "__main__":
    # usage (from backend/): python -m llm.speech_to_text.service ../note.wav
    with open(sys.argv[1], "rb") as f:
        print(process_audio(f.read()))
