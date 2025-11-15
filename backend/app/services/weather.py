from __future__ import annotations

import logging
from typing import Any, Dict

import httpx

from ..config import get_settings

LOGGER = logging.getLogger(__name__)


async def fetch_weather(lat: float, lon: float) -> Dict[str, Any]:
    settings = get_settings()
    if not settings.openweather_api_key:
        LOGGER.warning("OpenWeatherMap API key missing; returning stub weather.")
        return {
            "temp_c": 28,
            "humidity": 72,
            "precip_prob": 0.3,
            "description": "Partly cloudy",
        }

    params = {
        "lat": lat,
        "lon": lon,
        "appid": settings.openweather_api_key,
        "units": "metric",
        "exclude": "minutely",
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get("https://api.openweathermap.org/data/3.0/onecall", params=params)
        response.raise_for_status()
        data = response.json()

    current = data.get("current", {})
    daily = data.get("daily", [{}])
    precip_prob = (daily[0].get("pop") or 0) if daily else 0

    return {
        "temp_c": current.get("temp"),
        "humidity": current.get("humidity"),
        "precip_prob": precip_prob,
        "description": current.get("weather", [{}])[0].get("description", "N/A").title(),
        "raw": data,
    }

