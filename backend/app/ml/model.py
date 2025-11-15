from __future__ import annotations

import io
import logging
from pathlib import Path
from typing import Any, Dict

import numpy as np  # type: ignore
from PIL import Image  # type: ignore

try:
    import tensorflow as tf  # type: ignore
except ImportError:  # pragma: no cover
    tf = None  # type: ignore

from ..config import get_settings

LOGGER = logging.getLogger(__name__)


class PredictionResult:
    def __init__(self, disease_name_en: str, confidence: float):
        self.disease_name_en = disease_name_en
        self.confidence = confidence
    
    def __getitem__(self, key: str) -> Any:
        if key == "disease_name_en":
            return self.disease_name_en
        elif key == "confidence":
            return self.confidence
        raise KeyError(key)


class DiseaseClassifier:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.model = None
        self.class_names: list[str] = []
        self._load_model()

    def _load_model(self) -> None:
        model_path = Path(self.settings.model_path)
        if tf is None:
            LOGGER.warning("TensorFlow unavailable; using stub predictions.")
            return
        if not model_path.exists():
            LOGGER.warning("Model path %s not found; using stub predictions.", model_path)
            return
        try:
            self.model = tf.keras.models.load_model(model_path)
            labels_path = model_path / "labels.txt"
            if labels_path.exists():
                self.class_names = [line.strip() for line in labels_path.read_text().splitlines() if line.strip()]
            LOGGER.info("Loaded model from %s with %d labels.", model_path, len(self.class_names))
        except Exception as exc:  # pragma: no cover
            LOGGER.exception("Failed to load model: %s", exc)
            self.model = None

    def _prepare_image(self, file_bytes: bytes) -> np.ndarray:
        try:
            image = Image.open(io.BytesIO(file_bytes)).convert("RGB").resize((224, 224))
            if tf:
                array = tf.keras.preprocessing.image.img_to_array(image)
            else:
                array = np.array(image, dtype=np.float32)
            array = np.expand_dims(array / 255.0, axis=0)
            return array
        except Exception as e:
            LOGGER.error(f"Error preparing image: {e}")
            raise ValueError(f"Invalid image format: {str(e)}")

    def predict(self, file_bytes: bytes, crop_type: str | None = None) -> PredictionResult:
        if not file_bytes:
            raise ValueError("Empty file bytes provided.")

        if self.model is None or self.settings.enable_stub_predictions:
            return self._stub_prediction(crop_type)

        inputs = self._prepare_image(file_bytes)
        predictions = self.model.predict(inputs, verbose=0)[0]
        idx = int(np.argmax(predictions))
        confidence = float(predictions[idx])
        label = self.class_names[idx] if idx < len(self.class_names) else f"Class_{idx}"
        return PredictionResult(
            disease_name_en=label,
            confidence=round(confidence, 4),
        )

    def _stub_prediction(self, crop_type: str | None) -> PredictionResult:
        fallback = {
            "Tomato": ("Early blight", 0.91),
            "Potato": ("Late blight", 0.88),
            "Maize": ("Leaf blight", 0.87),
        }
        label, confidence = fallback.get(crop_type or "", ("Leaf spot", 0.82))
        return PredictionResult(disease_name_en=label, confidence=confidence)


classifier = DiseaseClassifier()

