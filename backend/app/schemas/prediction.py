from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class PredictResponse(BaseModel):
    label: str
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    treatment_steps: List[str] = Field(default_factory=list)
    fertilizer_advice: str = ""
    irrigation_advice: str = ""
    safety_notes: str = ""
    language: str = Field(default="en")
    meta: Optional[dict] = None


class PredictMeta(BaseModel):
    crop_type: Optional[str] = Field(default=None)
    language: Optional[str] = Field(default="en", pattern="^(en|kn|hi)$")
    lat: Optional[float] = None
    lon: Optional[float] = None
    soil: Optional[dict] = None
