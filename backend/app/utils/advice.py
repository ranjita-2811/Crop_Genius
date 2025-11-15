from __future__ import annotations

from typing import Any, Dict


def derive_irrigation_advice(weather: Dict[str, Any]) -> str:
    precip = weather.get("precip_prob", 0)
    temp = weather.get("temp_c", 26)
    humidity = weather.get("humidity", 70)

    if precip and precip >= 0.4:
        return "Rain expected soon, delay irrigation for 1-2 days."
    if temp >= 34 and humidity <= 50:
        return "High heat and low humidity — irrigate lightly in early morning."
    if humidity >= 80:
        return "Keep leaves dry; irrigate at soil level only."
    return "Maintain regular irrigation schedule and check soil moisture."


def derive_fertilizer_advice(weather: Dict[str, Any], soil: Dict[str, Any] | None = None) -> str:
    soil = soil or {}
    moisture = soil.get("recent_moisture")
    if moisture == "low":
        return "Apply balanced NPK after irrigating to avoid root burn."
    if moisture == "high":
        return "Skip fertilizer until soil dries to prevent leaching."
    temp = weather.get("temp_c", 26)
    if temp < 20:
        return "Cool weather — use light foliar feed instead of heavy NPK."
    return "Apply recommended NPK dose once disease pressure lowers."

