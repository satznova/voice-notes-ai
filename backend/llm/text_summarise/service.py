import os
from functools import lru_cache

import httpx
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from dotenv import load_dotenv
from .prompts import TEXT_SUMMARISE_FORMAT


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


def summarise_text(prompt: str) -> str | None:
    """
    Returns None on LLM/API failure instead of crashing or returning a misleading "".
    Raises RuntimeError if the LLM config is missing (caller maps it to 503).
    """
    client = get_client()  # outside try: config errors must propagate
    try:
        response = client.models.generate_content(
            model=os.getenv("LLM_MODEL"), contents=prompt
        )
        if not response.text:
            print("Error: empty response (possibly blocked by safety filters)")
            return None
        return response.text
    except genai_errors.APIError as e:
        print(f"ERROR: Gemini API error ({e.code}): {e.message}")
    except (httpx.TimeoutException, TimeoutError):
        print(f"ERROR: Request timed out after {TIMEOUT_SECONDS}s")
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}")
    return None


# Entry point guard (Equivalent to Java's public static void main): Ensures the file's startup code only runs when you launch that specific file directly
# When Python interpreter reads a .py file, it automatically sets a few special built-in variables (eg. __name__) before executing any code
# 1. Running directly: Python sets __name__ = "__main__"
# 2. Importing in another file: Python sets __name__ = "service"
if __name__ == "__main__":
    result = summarise_text(TEXT_SUMMARISE_FORMAT)
    if result:
        print(result)
