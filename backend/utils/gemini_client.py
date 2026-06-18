"""Async Gemini client with retry for ZapMart ExperimentOS."""
from __future__ import annotations

import asyncio
import json
import logging
import os
from typing import Any

from dotenv import load_dotenv

load_dotenv()

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

MODEL = "gemini-2.5-flash-lite"
MAX_RETRIES = 5
RETRY_BACKOFF_S = 3.0

_client: genai.Client | None = None


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            raise EnvironmentError("GEMINI_API_KEY is not set in environment / .env")
        _client = genai.Client(api_key=api_key)
    return _client


async def call_gemini(
    prompt: str,
    system_instruction: str = "",
    json_mode: bool = False,
) -> str | dict[str, Any]:
    """Call Gemini and return text or parsed dict.

    Retries up to MAX_RETRIES times on 503/UNAVAILABLE errors.
    Raises RuntimeError after all retries are exhausted.
    """
    client = _get_client()

    config = types.GenerateContentConfig(
        system_instruction=system_instruction if system_instruction else None,
        response_mime_type="application/json" if json_mode else "text/plain",
    )

    last_exc: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = await client.aio.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=config,
            )
            text = response.text
            if json_mode:
                return json.loads(text)
            return text

        except Exception as exc:
            exc_upper = str(exc).upper()
            is_retryable = "503" in exc_upper or "UNAVAILABLE" in exc_upper
            if not is_retryable or attempt == MAX_RETRIES:
                last_exc = exc
                break
            logger.warning(
                "Gemini attempt %d/%d failed (%s) — retrying in %gs",
                attempt, MAX_RETRIES, exc, RETRY_BACKOFF_S,
            )
            await asyncio.sleep(RETRY_BACKOFF_S)

    raise RuntimeError(
        f"Gemini call failed after {MAX_RETRIES} attempt(s): {last_exc}"
    )


async def call_gemini_safe(
    prompt: str,
    fallback: str,
    system_instruction: str = "",
    json_mode: bool = False,
) -> str | dict[str, Any]:
    """call_gemini with a hardcoded fallback returned on failure instead of raising."""
    try:
        return await call_gemini(prompt, system_instruction=system_instruction, json_mode=json_mode)
    except Exception as exc:
        logger.warning("Gemini unavailable — using fallback stub: %s", exc)
        return fallback


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    async def main() -> None:
        print(f"Model : {MODEL}")
        result = await call_gemini("Say hello from ZapMart ExperimentOS")
        print(f"Response: {result}")

    asyncio.run(main())
