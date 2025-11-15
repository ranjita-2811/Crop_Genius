from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    language: str = Field(default="en", pattern="^(en|kn|hi)$")
    crop_type: Optional[str] = None
    message: str
    weather: Dict[str, Any] | None = None
    soil: Dict[str, Any] | None = None
    prediction: Dict[str, Any] | None = None


class ChatResponse(BaseModel):
    language: str
    disease_name_en: str
    disease_confidence: float
    human_text: str
    treatment_steps: list[str]
    fertilizer_advice: str
    irrigation_advice: str
    safety_notes: str

