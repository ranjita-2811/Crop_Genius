from __future__ import annotations

import logging
from typing import Optional

import httpx  # type: ignore

from ..config import get_settings

LOGGER = logging.getLogger(__name__)


async def translate_text(text: str, target_language: str) -> str:
    settings = get_settings()
    if not text or target_language == "en":
        return text

    if not settings.google_translate_api_key:
        LOGGER.warning("Google Translate API key missing; returning original text.")
        return text

    url = "https://translation.googleapis.com/language/translate/v2"
    params = {"key": settings.google_translate_api_key}
    payload = {"q": text, "target": target_language}

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(url, params=params, json=payload)
        response.raise_for_status()
        data = response.json()

    translations = data.get("data", {}).get("translations", [])
    if translations:
        return translations[0].get("translatedText", text)
    return text

