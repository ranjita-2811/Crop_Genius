from __future__ import annotations

import json
import logging
import os
import tempfile
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from PIL import Image
import imagehash

from ..config import get_settings
from ..dependencies import get_database
from ..ml.dataset_loader import load_dataset_hashes, get_best_match, get_dataset_size
from ..schemas.prediction import PredictMeta, PredictResponse
from ..services.assistant import generate_chat_response
from ..services.translate import translate_text
from ..services.weather import fetch_weather
from ..utils.advice import derive_fertilizer_advice, derive_irrigation_advice

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/predict", tags=["prediction"])

# Load dataset at startup (non-blocking, will retry on first request if fails)
try:
    load_dataset_hashes()
except Exception as e:
    logger.warning(f"Failed to load dataset at startup: {e}. Will retry on first request.")


@router.post("/", response_model=PredictResponse)
async def predict_disease(
    file: UploadFile = File(...),
    crop: str = Form(None),
    latitude: float = Form(None),
    longitude: float = Form(None),
    lang: str = Query('en'),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PredictResponse:
    """Predict crop disease from uploaded image using hash-based matching."""
    settings = get_settings()
    
    # Ensure dataset is loaded (retry if startup failed)
    try:
        from ..ml.dataset_loader import get_dataset_size
        if get_dataset_size() == 0:
            logger.info("Dataset not loaded, attempting to load now...")
            load_dataset_hashes()
    except Exception as e:
        logger.warning(f"Dataset loading issue: {e}")
    
    try:
        file_bytes = await file.read()
        if not file_bytes or len(file_bytes) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Empty file uploaded. Please upload a valid image file."
            )
        
        # Validate file type
        if file.content_type and not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type: {file.content_type}. Please upload an image file (JPG, PNG, etc.)."
            )
        
        # Save to temporary file and compute hash
        suffix = os.path.splitext(file.filename or 'image.jpg')[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        
        try:
            img = Image.open(tmp_path).convert('RGB')
            uploaded_hash = str(imagehash.average_hash(img))
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid image: {str(e)}"
            )
        finally:
            # Clean up temp file
            try:
                os.remove(tmp_path)
            except:
                pass
        
        # Find best match in dataset
        match_result = get_best_match(uploaded_hash)
        
        if match_result is None:
            label_en = 'Unknown Disease'
            confidence = 0.0
            distance = 999
            explanation_en = 'No matching disease pattern found in dataset.'
        else:
            best_item = match_result['item']
            distance = match_result['distance']
            label_en = best_item['label']
            # Confidence decreases with distance (64 is max hamming distance)
            confidence = max(0.0, 1.0 - (distance / 64.0))
            explanation_en = f"Detected: {label_en} (confidence: {confidence:.1%})"
        
        # Translate label and explanation if needed
        # Map lang codes: 'kn' -> 'kn', 'hi' -> 'hi', 'en' -> 'en'
        target_lang = lang if lang in ['kn', 'hi'] else 'en'
        label = await translate_text(label_en, target_lang) if target_lang != 'en' else label_en
        explanation = await translate_text(explanation_en, target_lang) if target_lang != 'en' else explanation_en
        
        # Translate treatment steps and advice
        treatment_steps_en = [
            'Inspect affected areas carefully',
            'Remove infected leaves if possible',
            'Apply recommended fungicide',
            'Ensure proper ventilation',
            'Monitor plant for improvement'
        ]
        if target_lang != 'en':
            treatment_steps = []
            for step in treatment_steps_en:
                translated = await translate_text(step, target_lang)
                treatment_steps.append(translated)
        else:
            treatment_steps = treatment_steps_en
        
        fertilizer_advice_en = 'Continue with balanced NPK fertilizer'
        irrigation_advice_en = 'Water at base, avoid wetting leaves'
        safety_notes_en = 'Wear gloves and follow pesticide label instructions.'
        
        fertilizer_advice = await translate_text(fertilizer_advice_en, target_lang) if target_lang != 'en' else fertilizer_advice_en
        irrigation_advice = await translate_text(irrigation_advice_en, target_lang) if target_lang != 'en' else irrigation_advice_en
        safety_notes = await translate_text(safety_notes_en, target_lang) if target_lang != 'en' else safety_notes_en
        
        # Build response
        result = PredictResponse(
            label=label,
            confidence=confidence,
            explanation=explanation,
            treatment_steps=treatment_steps,
            fertilizer_advice=fertilizer_advice,
            irrigation_advice=irrigation_advice,
            safety_notes=safety_notes,
            language=lang,
        )
        
        # Store in database (optional, won't fail if MongoDB unavailable)
        if db is not None:
            try:
                await db[settings.mongo_collection_scans].insert_one(
                    {
                        "created_at": datetime.now(timezone.utc),
                        "file_name": file.filename,
                        "crop_type": crop,
                        "location": {"lat": latitude, "lon": longitude} if latitude and longitude else None,
                        "language": lang,
                        "result": result.model_dump(),
                    }
                )
            except Exception as db_err:
                logger.warning(f"Failed to store prediction in database: {db_err}")
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error processing prediction")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process image: {str(e)}"
        )


@router.get("/status")
async def predict_status():
    """Check dataset loader status."""
    dataset_size = get_dataset_size()
    return {
        "status": "ready",
        "dataset_loaded": dataset_size > 0,
        "dataset_size": dataset_size
    }

