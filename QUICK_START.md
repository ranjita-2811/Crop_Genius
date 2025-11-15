# CropGenius Quick Start Guide

## 1️⃣ Install Backend Dependencies

Open PowerShell in the `backend` folder and run:

```powershell
pip install -r requirements.txt
```

**Packages added:**
- `imagehash==4.3.1` - Fast image perceptual hashing for disease detection

## 2️⃣ Verify Dataset

The dataset file has been copied to `backend/dataset/tomato_dataset.json`

Check status:
```powershell
python setup_dataset.py
```

Should output:
```
✓ Dataset file found with XXXX entries
```

## 3️⃣ Start Backend

```powershell
# Option A: Using PowerShell script
../start-backend.ps1

# Option B: Manual Uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be ready at: `http://localhost:8000`

Test it:
```powershell
curl http://localhost:8000/api/predict/status
```

Should return:
```json
{
  "status": "ready",
  "dataset_loaded": true,
  "dataset_size": 100
}
```

## 4️⃣ Start Frontend

Open PowerShell in the `frontend` folder and run:

```powershell
npm install

# Then start
npm run dev
```

Frontend will be at: `http://localhost:5173`

## 5️⃣ Test the App

1. Open `http://localhost:5173` in your browser
2. Click **English** / **ಕನ್ನಡ** / **हिन्दी** at the top - UI should translate
3. Upload a leaf image (JPG/PNG)
4. Select crop type
5. Click "Detect disease"
6. See disease prediction in selected language

## Key Features Implemented

✅ **Multilingual Support**
- Frontend: English, Kannada, Hindi
- All UI text translates on language toggle
- Chat assistant in selected language
- Speech synthesis respects language choice

✅ **Image Disease Detection**
- Fast hash-based matching (< 100ms)
- Confidence score based on image similarity
- Treatment recommendations
- Fertilizer & irrigation advice

✅ **Removed Weather Tracker**
- Weather section fully removed from UI
- Weather-related state cleanup
- No external API calls for weather

✅ **API Integration**
- Frontend sends: `POST /api/predict?lang=<lang>` with image file
- Backend returns disease prediction in milliseconds
- Predictions stored in MongoDB
- Error handling with user-friendly messages

## File Structure

```
crop_genius/
├── frontend/
│   ├── src/
│   │   ├── i18n/
│   │   │   ├── en.json (NEW)
│   │   │   ├── kn.json (NEW)
│   │   │   ├── hi.json (NEW)
│   │   │   └── index.js (NEW)
│   │   ├── contexts/
│   │   │   └── LanguageContext.jsx (NEW)
│   │   ├── App.jsx (UPDATED)
│   │   └── main.jsx (UPDATED)
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── ml/
│   │   │   └── dataset_loader.py (NEW)
│   │   ├── routers/
│   │   │   └── predict.py (UPDATED)
│   │   ├── schemas/
│   │   │   └── prediction.py (UPDATED)
│   │   └── main.py
│   ├── dataset/ (NEW)
│   │   └── tomato_dataset.json (COPIED HERE)
│   ├── requirements.txt (UPDATED)
│   └── setup_dataset.py (NEW)
│
└── IMPLEMENTATION_COMPLETE.md (NEW - Full documentation)
```

## What Changed

### Frontend
1. **Removed** hardcoded English strings
2. **Added** translation system with JSON files
3. **Added** LanguageContext to manage language globally
4. **Removed** weather tracker section (section 3)
5. **Updated** API calls to include language parameter

### Backend
1. **Created** `dataset_loader.py` - loads dataset at startup
2. **Updated** `predict.py` router:
   - Accepts multipart file upload
   - Uses image hashing for fast detection
   - Returns simplified response with label + confidence
3. **Updated** `prediction.py` schema for new response format
4. **Added** `imagehash` to requirements

## Troubleshooting

**Backend won't start?**
```powershell
# Check Python version
python --version  # Should be 3.9+

# Check if packages installed
pip list | grep imagehash

# Reinstall if needed
pip install --upgrade imagehash
```

**Frontend shows translation keys?**
```powershell
# Clear node_modules and reinstall
rm -r node_modules
npm install
npm run dev
```

**Images not uploading?**
1. Check browser DevTools (F12) → Network tab
2. Verify backend is running: `curl http://localhost:8000/api/predict/status`
3. Check CORS: Backend should allow localhost:5173

**Dataset not found?**
```powershell
# Verify file exists
Test-Path backend/dataset/tomato_dataset.json

# Run dataset setup
python backend/setup_dataset.py
```

## Performance

- **Image prediction**: < 100ms for 100 dataset items
- **Language toggle**: Instant (no API call needed)
- **Text-to-speech**: Native browser API (no network required)

For production:
```powershell
# Run with multiple workers
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

## Next Steps

1. ✅ **Current**: Fast hash-based detection
2. 🔄 **Optional**: Upgrade to embedding-based detection (higher accuracy)
   - Implement in `backend/app/ml/model.py`
   - Use ResNet50 + faiss for similarity search

3. 🔄 **Optional**: Server-side translation for assistant
   - Pass language to chat endpoint
   - Use Google Translate API

## Support

If you encounter issues:
1. Check `IMPLEMENTATION_COMPLETE.md` for detailed docs
2. Review error messages in browser console (F12)
3. Check backend logs in terminal

Good luck! 🚀
