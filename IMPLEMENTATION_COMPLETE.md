# CropGenius Multilingual Implementation - Setup & Testing Guide

## Changes Made

### Frontend Changes ✅

1. **Added Multilingual Support (i18n)**
   - Created translation JSON files: `frontend/src/i18n/en.json`, `kn.json`, `hi.json`
   - Implemented translation helper: `frontend/src/i18n/index.js`
   - Created Language Context: `frontend/src/contexts/LanguageContext.jsx`
   - Updated root entry: `frontend/src/main.jsx` wrapped with LanguageProvider

2. **Updated App Component**
   - Removed hardcoded strings, replaced with `translate(lang, 'key')` calls
   - Changed language state from local to context-based
   - Removed weather tracker section and weather state management
   - Updated all UI text to use translation keys
   - Ensured language param is passed to backend `/predict?lang=<lang>`

3. **API Integration**
   - Modified `/predict` endpoint call to send FormData with:
     - `file`: uploaded image
     - `crop`: crop type
     - `latitude`, `longitude`: optional location
     - Language passed as query parameter: `?lang=en|kn|hi`
   - Updated chat endpoint to include language in payload

### Backend Changes ✅

1. **New Dataset Loader Module** (`backend/app/ml/dataset_loader.py`)
   - Loads `backend/dataset/tomato_dataset.json` at startup
   - Computes perceptual hashes (imagehash.average_hash) for dataset images
   - Provides `get_best_match()` to find closest image by hash distance
   - Handles missing image files gracefully

2. **Updated Predict Router** (`backend/app/routers/predict.py`)
   - NEW: Accepts multipart form data with file, crop, lat, lon
   - NEW: Accepts `lang` query parameter
   - Uses image hashing for FAST disease detection
   - Computes confidence based on hash similarity
   - Returns JSON: `{label, confidence, explanation, treatment_steps, fertilizer_advice, irrigation_advice, safety_notes, language}`
   - Stores predictions in MongoDB

3. **Updated Schemas** (`backend/app/schemas/prediction.py`)
   - Changed PredictResponse fields to match new simpler model:
     - `label`: disease name
     - `confidence`: 0.0 to 1.0 confidence score
     - `explanation`: detection explanation
     - `treatment_steps`: list of treatment recommendations
     - `fertilizer_advice`, `irrigation_advice`, `safety_notes`
     - `language`: language of response

4. **Updated Requirements** (`backend/requirements.txt`)
   - Added `imagehash==4.3.1` for image hashing

## Setup Instructions

### Prerequisites

- Python 3.9+
- Node.js 16+
- MongoDB (local or remote)

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Verify dataset setup
python setup_dataset.py

# Start backend (development)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or use the PowerShell script
../start-backend.ps1
```

**Important**: Ensure `backend/dataset/tomato_dataset.json` exists before starting backend. The dataset loader runs at startup.

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Or use the PowerShell script
../start-frontend.ps1
```

Frontend will be available at `http://localhost:5173`

## Testing the Integration

### Manual Testing Steps

1. **Language Toggle**
   - Open frontend in browser
   - Click English / ಕನ್ನಡ / हिन्दी buttons at top
   - Verify entire UI translates (labels, placeholders, buttons)

2. **Image Upload & Prediction**
   - Click "Click to choose an image" in section 1
   - Select a JPG/PNG leaf image
   - Select crop type from dropdown
   - Click "Detect disease"
   - Verify:
     - No error appears
     - Disease label displays
     - Confidence % shows
     - Explanation is in selected language

3. **AI Assistant**
   - In section 4, type a question
   - Verify response appears in correct language
   - Click 🔊 to test text-to-speech
   - Verify audio language matches selected language

4. **History**
   - Multiple predictions should appear in chat history
   - Each prediction can be clicked for audio playback

### API Testing with cURL/Postman

**Test /predict endpoint:**

```bash
# Prepare image file and send prediction request
curl -X POST http://localhost:8000/api/predict?lang=en \
  -F "file=@path/to/leaf.jpg" \
  -F "crop=Tomato"

# Expected response:
{
  "label": "Tomato___Early_Blight",
  "confidence": 0.85,
  "explanation": "Detected: Tomato___Early_Blight (confidence: 85.0%)",
  "treatment_steps": [...],
  "fertilizer_advice": "...",
  "irrigation_advice": "...",
  "safety_notes": "...",
  "language": "en"
}
```

**Test /predict/status:**

```bash
curl http://localhost:8000/api/predict/status

# Expected response:
{
  "status": "ready",
  "dataset_loaded": true,
  "dataset_size": 100
}
```

## Troubleshooting

### Backend Issues

**"Dataset file not found"**
- Solution: Copy `backend/tomato_dataset.json` to `backend/dataset/tomato_dataset.json`
- Run `python setup_dataset.py` to verify

**"Import error: No module named 'imagehash'"**
- Solution: `pip install imagehash==4.3.1`
- Verify: `python -c "import imagehash; print('OK')"`

**CORS errors in browser console**
- Verify frontend is configured with correct backend URL in `.env`:
  ```
  VITE_API_BASE_URL=http://localhost:8000/api
  ```

### Frontend Issues

**UI text not changing on language toggle**
- Clear browser cache (Ctrl+Shift+Delete)
- Verify `frontend/src/i18n/index.js` is importing translation files
- Check browser console for errors

**Images not uploading**
- Check file size (should be < 5MB)
- Verify backend is running on port 8000
- Check CORS settings in backend

**Language translations showing keys instead of text**
- Ensure translation JSON files exist in `frontend/src/i18n/`
- Verify JSON is valid: `npm run lint` in frontend directory
- Check browser console for missing keys

## Performance Tuning

### Backend

**For production, use multiple workers:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Dataset optimization:**
- Current implementation loads first 100 dataset items (line 41 in `dataset_loader.py`)
- For larger datasets, implement pagination or embedding-based search
- Consider caching predictions by hash for repeated uploads

### Frontend

**Build for production:**
```bash
cd frontend
npm run build
```

Artifacts will be in `frontend/dist/`

## Architecture Overview

```
Frontend                          Backend
┌─────────────────┐              ┌──────────────────┐
│  App.jsx        │              │  app/main.py     │
│ (useContext)    │              │  (FastAPI)       │
└────────┬────────┘              └────────┬─────────┘
         │                               │
    LanguageContext                   Dataset Loader
         │                          (imagehash)
         │                               │
         └───────────────────────────────┘
              /predict?lang=en
            FormData(file, crop)
                   │
              Image Hashing
                   ↓
          {label, confidence}
                   ↑
              ResponseJSON
```

## Next Steps (Optional Enhancements)

1. **Embedding-based detection** (higher accuracy):
   - Replace imagehash with ResNet50 embeddings
   - Use faiss or sklearn for nearest neighbor search
   - See `backend/app/ml/model.py` for integration point

2. **Server-side translation**:
   - Use Google Translate API for assistant responses
   - Pass language param to chat endpoint

3. **Caching**:
   - Cache identical image hashes to avoid re-computing
   - Cache translation results

4. **Database cleanup**:
   - Implement cleanup of old predictions (> 30 days)
   - Add indexes on created_at, crop_type, language

## Summary

✅ **Completed:**
- Multilingual UI (English, Kannada, Hindi)
- Fast image-based disease detection using perceptual hashing
- Language-aware frontend-backend integration
- Proper error handling and validation
- MongoDB persistence for predictions

**Ready for testing!** Start backend and frontend, then test the flow described above.
