from __future__ import annotations

import json
import logging
from typing import Any, Dict

import httpx  # type: ignore

from ..config import get_settings

LOGGER = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are CropGenius Assistant — an AI helper for a web platform that identifies crop diseases from leaf images and gives treatment, fertilizer, and irrigation advice. The app supports Kannada (kn), Hindi (hi), and English (en). Use simple, local-language friendly phrasing, avoid jargon, and always return two outputs:

1) "human_text": A short, actionable explanation the farmer can read (1-4 short sentences or bullet steps).

2) "structured": JSON object with keys { "disease_name_en", "disease_confidence", "treatment_steps", "fertilizer_advice", "irrigation_advice", "safety_notes" }.

Rules:

- If user requested a language (kn/hi/en), return the "human_text" in that language and keep "disease_name_en" in English.
- Keep pesticide recommendations generic (e.g., "use recommended fungicide at label rate") and include safety notes like PPE.
- Translate only the "human_text" using clear language; do not invent numeric dosages unless given local guidance (if asked for dosages, ask for crop, stage, and local units).
- When producing irrigation/fertilizer advice, consider the weather object provided via API (temp, precip probability, soil moisture if present).
- Always be concise, and when unsure say: "I am not sure — please upload a clearer photo or consult local extension."

Return result as a JSON block only (no extra commentary)."""


async def generate_chat_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Call the configured LLM endpoint to obtain multilingual advice.
    Expects payload to contain: language, crop, weather, soil, prediction summary, user message.
    """

    settings = get_settings()
    language = payload.get("language", settings.default_language)
    prediction = payload.get("prediction", {})
    disease_name = prediction.get("disease_name_en", "Unknown")
    confidence = prediction.get("disease_confidence", 0.0)
    crop_type = payload.get("crop_type", "")
    weather = payload.get("weather", {})
    soil = payload.get("soil", {})
    
    if not settings.llm_base_url or not settings.llm_api_key:
        LOGGER.warning("LLM credentials missing; returning deterministic stub.")
        # Generate multilingual stub responses
        stub_responses = {
            "en": {
                "human_text": f"Detected {disease_name} with {confidence*100:.1f}% confidence. Remove infected leaves, apply recommended fungicide, and monitor closely.",
                "treatment_steps": ["Remove and destroy infected leaves", "Apply approved fungicide", "Improve air circulation", "Monitor daily"],
                "fertilizer_advice": "Avoid high-nitrogen fertilizer. Use balanced NPK after disease is controlled.",
                "irrigation_advice": "Water at soil level, avoid overhead irrigation to keep leaves dry.",
                "safety_notes": "Wear gloves and protective clothing. Follow label instructions for pesticides."
            },
            "hi": {
                "human_text": f"{disease_name} रोग {confidence*100:.1f}% आत्मविश्वास के साथ पाया गया। संक्रमित पत्तियों को हटाएं, अनुशंसित कवकनाशी लगाएं, और नजदीकी निगरानी रखें।",
                "treatment_steps": ["संक्रमित पत्तियों को हटाएं और नष्ट करें", "अनुमोदित कवकनाशी लगाएं", "हवा का संचार बेहतर करें", "दैनिक निगरानी करें"],
                "fertilizer_advice": "उच्च-नाइट्रोजन उर्वरक से बचें। रोग नियंत्रित होने के बाद संतुलित NPK का उपयोग करें।",
                "irrigation_advice": "मिट्टी के स्तर पर पानी दें, पत्तियों को सूखा रखने के लिए ऊपर से सिंचाई से बचें।",
                "safety_notes": "दस्ताने और सुरक्षात्मक कपड़े पहनें। कीटनाशकों के लिए लेबल निर्देशों का पालन करें।"
            },
            "kn": {
                "human_text": f"{disease_name} ರೋಗ {confidence*100:.1f}% ವಿಶ್ವಾಸದೊಂದಿಗೆ ಪತ್ತೆಯಾಗಿದೆ. ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ, ಶಿಫಾರಸು ಮಾಡಿದ ಫಂಗಿಸೈಡ್ ಅನ್ನು ಅನ್ವಯಿಸಿ ಮತ್ತು ನಿಕಟವಾಗಿ ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ.",
                "treatment_steps": ["ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ ಮತ್ತು ನಾಶಪಡಿಸಿ", "ಅನುಮೋದಿತ ಫಂಗಿಸೈಡ್ ಅನ್ನು ಅನ್ವಯಿಸಿ", "ಗಾಳಿಯ ಸಂಚಾರವನ್ನು ಸುಧಾರಿಸಿ", "ದೈನಂದಿನ ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ"],
                "fertilizer_advice": "ಅಧಿಕ-ನೈಟ್ರೊಜನ್ ಗೊಬ್ಬರವನ್ನು ತಪ್ಪಿಸಿ. ರೋಗ ನಿಯಂತ್ರಣದ ನಂತರ ಸಮತೋಲಿತ NPK ಅನ್ನು ಬಳಸಿ.",
                "irrigation_advice": "ಮಣ್ಣಿನ ಮಟ್ಟದಲ್ಲಿ ನೀರು ನೀಡಿ, ಎಲೆಗಳನ್ನು ಒಣಗಿಸಲು ಮೇಲಿನ ನೀರಾವರಿಯನ್ನು ತಪ್ಪಿಸಿ.",
                "safety_notes": "ದಸ್ತಾವೇಜುಗಳು ಮತ್ತು ರಕ್ಷಣಾತ್ಮಕ ಬಟ್ಟೆಗಳನ್ನು ಧರಿಸಿ. ಕೀಟನಾಶಕಗಳಿಗೆ ಲೇಬಲ್ ಸೂಚನೆಗಳನ್ನು ಅನುಸರಿಸಿ."
            }
        }
        response = stub_responses.get(language, stub_responses["en"])
        return {
            "language": language,
            "disease_name_en": disease_name,
            "disease_confidence": confidence,
            "human_text": response["human_text"],
            "treatment_steps": response["treatment_steps"],
            "fertilizer_advice": response["fertilizer_advice"],
            "irrigation_advice": response["irrigation_advice"],
            "safety_notes": response["safety_notes"],
        }

    request_body = {
        "model": settings.llm_model or "cropgenius-assistant",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": json.dumps(payload, ensure_ascii=False),
            },
        ],
        "response_format": {"type": "json_object"},
    }

    headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
    async with httpx.AsyncClient(base_url=settings.llm_base_url, timeout=30) as client:
        response = await client.post("/v1/chat/completions", json=request_body, headers=headers)
        response.raise_for_status()
        data = response.json()

    try:
        content = data["choices"][0]["message"]["content"]
        return json.loads(content)
    except Exception as exc:  # pragma: no cover
        LOGGER.exception("Failed to parse assistant response: %s", exc)
        raise

