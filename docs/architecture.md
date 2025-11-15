# CropGenius Architecture & ML Plan

## Dataset Strategy

- **PlantVillage (Kaggle)** – 50k+ labeled images covering 38 crop/disease classes; ideal baseline.
- **New Plant Diseases Dataset** – complements PlantVillage with field-like lighting; use for augmentation.
- **Crop-specific add-ons** – tomato or maize datasets from Kaggle to boost high-value crops.

### Workflow
1. Download datasets via Kaggle CLI inside `notebooks/`.
2. Merge into `data/raw/plantvillage` etc.
3. Split into train/val/test (80/10/10) with stratified sampling.
4. Apply augmentations (flip, rotation, color jitter, cutout) using `tf.keras.preprocessing` or `imgaug`.
5. Log metrics/confusion matrices to TensorBoard.

## Model Plan

- Base: `MobileNetV2` (or V3) pretrained on ImageNet.
- Replace top with `GlobalAveragePooling2D` + `Dropout(0.2)` + dense softmax (#classes).
- **Stage 1**: freeze base, train new head for 5 epochs (Adam, lr=1e-3).
- **Stage 2**: unfreeze last 30 layers, fine-tune with low lr (1e-4) + cosine decay.
- Target: ≥88% validation accuracy; monitor per-class recall.
- Export: `SavedModel` to `backend/models/mobilenet_v2/`.
- Future: quantize (TensorFlow Lite) for edge/mobile.

## Backend Overview

```
backend/app
├── main.py            # FastAPI app factory + CORS
├── config.py          # Settings (env driven)
├── dependencies.py    # Mongo client helpers
├── ml/model.py        # MobileNet wrapper + stub fallback
├── services/
│   ├── weather.py     # OpenWeatherMap proxy
│   ├── translate.py   # Google Translate wrapper
│   └── assistant.py   # Cursor/LLM system prompt bridge
├── utils/advice.py    # Fertilizer/irrigation heuristics
├── routers/
│   ├── predict.py     # POST /api/predict
│   ├── chat.py        # POST /api/chat
│   └── weather.py     # GET /api/weather
└── schemas/           # Pydantic models for I/O
```

## Frontend Overview

- **Stack**: React + Vite, Tailwind CSS, Recharts, Axios.
- **Flows**:
  - Upload leaf photo → show prediction card, treatment steps, weather-driven advice.
  - Weather dashboard with precipitation/temp chart and irrigation flags.
  - Multilingual chat assistant panel (Kannada, Hindi, English).
- **State**: keep selected language, GPS coords, weather, last scans, chat history.
- **Charts**: `Recharts` line/area chart for 7-day forecast.

## Deployment Checklist

1. Containerize backend (`Dockerfile`) and set env secrets.
2. Use MongoDB Atlas for persistence.
3. Host frontend on Vercel/Netlify; configure Vite env `VITE_API_BASE_URL`.
4. Set up CI to run lint + pytest + React tests.
5. Collect user images via `/predict` uploads, store S3/Cloud Storage for retraining.

