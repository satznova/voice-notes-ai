import os
import sys

import httpx
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from dotenv import load_dotenv
from prompts import TEXT_SUMMARISE_FORMAT


load_dotenv()  # reads LLM_API_KEY_GEMINI from .env

LLM_API_KEY = os.getenv("LLM_API_KEY_GEMINI")
LLM_MODEL = os.getenv("LLM_MODEL")

if not LLM_API_KEY or not LLM_MODEL:
    sys.exit("Missing LLM_API_KEY_GEMINI or LLM_MODEL in .env")

TIMEOUT_SECONDS = 30

client = genai.Client(
    api_key=LLM_API_KEY,
    http_options=types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000),  # milliseconds
)

def summarise_text(prompt: str) -> str | None: 
    """
    The method returns None instead of crashing the program or returning a misleading empty string ""
    None is Python's equivalent of null.
    """
    try:
        response = client.models.generate_content(model=LLM_MODEL, contents=prompt)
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
    result = ask(TEXT_SUMMARISE_FORMAT)
    if result:
        print(result)
