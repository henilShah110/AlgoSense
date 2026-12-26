
import os
from typing import TypeVar

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing")

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=30000,
        retry_options=types.HttpRetryOptions(
            attempts=1,
        ),
    ),
)

T = TypeVar("T", bound=BaseModel)


def generate_response(
    prompt: str,
    system_instruction: str,
) -> str:

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction
        ),
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response.text


def generate_structured_response(
    prompt: str,
    system_instruction: str,
    response_schema: type[T],
) -> T:

    schema = response_schema.model_json_schema()

    schema.pop("additionalProperties", None)

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=schema,
        ),
    )

    if not response.text:
        raise RuntimeError(
            "Gemini returned an empty structured response"
        )

    return response_schema.model_validate_json(
        response.text
    )
