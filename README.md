# CropGenius Platform

End-to-end prototype for crop disease detection, multilingual agronomy assistance, and weather-aware irrigation/fertilizer advice.

## 1. Features
- **FastAPI backend** loads a MobileNetV2 classifier (or stub) and exposes `/api/predict`, `/api/chat`, `/api/weather`.
- **React + Tailwind frontend** with image uploads, weather chart (Recharts), and assistant chat in English, Kannada, or Hindi.
- **Weather + soil logic** transforms OpenWeatherMap data into actionable irrigation/fertilizer recommendations.
- **Translation & assistant bridge** ready for Google Translate API + Cursor (or any OpenAI-compatible) LLM endpoint.
- **MongoDB persistence** for scans and chat history.

## 2. ML & Dataset Plan
| Dataset | Why |
|---------|-----|
| [PlantVillage](https://www.kaggle.com/datasets/emmarex/plantdisease) | 50k+ balanced images, ideal baseline for MobileNet transfer learning. |
| [New Plant Diseases Dataset](https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset) | Field-like lighting, supplements PlantVillage for augmentation. |
| Crop-specific sets (Tomato, Maize, Cotton) | Focus on local priority crops; fine-tune final layers with farmer images. |

**Training outline**
1. Download via Kaggle CLI into `notebooks/data/raw/`.
2. Split 80/10/10; use `tf.data` pipelines + augmentations (flip, rotation, hue, zoom).
3. Transfer learn MobileNetV2: freeze base 5 epochs → unfreeze last 30 layers with low LR.
4. Export SavedModel to `backend/models/mobilenet_v2/` (+ `labels.txt`).
5. Quantize/prune later for on-device inference.

## 3. Backend Setup (PowerShell)
```powershell
cd C:\Users\RSGod\Desktop\crop_genius\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env   # fill API keys & Mongo URL
uvicorn app.main:app --reload --port 8000
```

### Environment variables (`backend/.env`)
```
OPENWEATHER_API_KEY=<required for live weather>
GOOGLE_TRANSLATE_API_KEY=<optional if assistant returns en text>
MONGO_URL=mongodb://localhost:27017
MONGO_DB_NAME=cropgenius
MODEL_PATH=models/mobilenet_v2
LLM_BASE_URL=https://api.cursor.sh
LLM_API_KEY=<Cursor/LLM key>
DEFAULT_LANGUAGE=en
ENABLE_STUB_PREDICTIONS=true
```

## 4. Frontend Setup (PowerShell)
```powershell
cd C:\Users\RSGod\Desktop\crop_genius\frontend
pnpm install        # or npm install
Copy-Item .env.example .env -ErrorAction SilentlyContinue
pnpm dev            # http://localhost:5173
```
Set `VITE_API_BASE_URL` (default `http://localhost:8000/api`) as needed.

## 5. Running the Workflow
1. **Start backend** (`uvicorn app.main:app --reload`).
2. **Start frontend** (`pnpm dev`).
3. Visit `http://localhost:5173`, select language, upload an image, set GPS/soil, and click “Detect disease.”
4. Trigger weather sync to see 7-day chart; chat with the assistant for localized tips.

## 6. API Contract
```json
{
  "language": "kn|hi|en",
  "disease_name_en": "string",
  "disease_confidence": 0.0,
  "human_text": "localized summary",
  "treatment_steps": ["step1", "step2"],
  "fertilizer_advice": "string",
  "irrigation_advice": "string",
  "safety_notes": "string"
}
```

## 7. Next Steps
- Replace stub model with trained MobileNet checkpoint.
- Connect Google Translate + OpenWeatherMap keys.
- Deploy backend via Docker (Render/Fly) and host frontend on Vercel/Netlify.
- Collect 100–500 local farmer images for fine-tuning and continuous evaluation.

## 8. Kaggle Download (PowerShell)
```powershell
cd C:\Users\RSGod\Desktop\crop_genius
mkdir -Force datasets
cd datasets
kaggle datasets download -d emmarex/plantdisease -p plantvillage --unzip
kaggle datasets download -d vipoooool/new-plant-diseases-dataset -p new_plant --unzip
```
> Requires [`kaggle` CLI](https://www.kaggle.com/docs/api) with API token placed in `%USERPROFILE%\.kaggle\kaggle.json`.

