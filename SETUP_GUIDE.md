# CropGenius Setup & Run Guide (PowerShell)

## Quick Start

### Option 1: Use Startup Scripts (Recommended)

**Terminal 1 - Backend:**
```powershell
cd C:\Users\RSGod\Desktop\crop_genius
.\start-backend.ps1
```

**Terminal 2 - Frontend:**
```powershell
cd C:\Users\RSGod\Desktop\crop_genius
.\start-frontend.ps1
```

### Option 2: Manual Setup

#### Step 1: Backend Setup

```powershell
# Navigate to backend
cd C:\Users\RSGod\Desktop\crop_genius\backend

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# If venv doesn't exist, create it:
# python -m venv .venv
# .\.venv\Scripts\Activate.ps1
# python -m pip install --upgrade pip
# pip install fastapi uvicorn[standard] numpy pillow httpx motor pydantic-settings python-multipart

# Start server (use port 8001 if 8000 is busy)
python -m uvicorn app.main:app --port 8001
```

Backend will be available at: `http://localhost:8001`
API docs at: `http://localhost:8001/docs`

#### Step 2: Frontend Setup

**Open a NEW PowerShell window:**

```powershell
# Navigate to frontend
cd C:\Users\RSGod\Desktop\crop_genius\frontend

# Install dependencies (first time only)
npm install

# Start dev server
npm start
# OR
npm run dev
```

Frontend will be available at: `http://localhost:5173`

## Features

✅ **Image Upload & Disease Detection**
- Upload crop leaf images (JPG, PNG)
- Automatic disease detection with confidence scores
- Error handling for invalid images

✅ **Multilingual Support (Hindi, Kannada, English)**
- Switch languages using top-right buttons
- AI assistant responds in selected language
- All UI text adapts to language choice

✅ **Voice Assistant**
- 🔊 Button on each assistant message to listen
- 🔊 Button on prediction results
- Auto-plays responses in selected language
- Supports regional accents (en-IN, hi-IN, kn-IN)
- Stop button to cancel playback

✅ **Weather Integration**
- Enter latitude/longitude or use "Use my location"
- Sync weather data
- 7-day forecast chart
- Weather-based irrigation/fertilizer advice

✅ **AI Chat Assistant**
- Ask questions in your chosen language
- Get crop care advice
- Voice playback for all responses

## Troubleshooting

### Port Already in Use
If port 8000 is busy, the backend will try 8001 automatically, or you can specify:
```powershell
python -m uvicorn app.main:app --port 8001
```

Then update frontend `.env` file:
```
VITE_API_BASE_URL=http://localhost:8001/api
```

### Image Processing Errors
- Ensure image is valid JPG/PNG format
- Check file size (should be reasonable, not too large)
- Try a different image if errors persist

### Voice Not Working
- Ensure browser supports Web Speech API (Chrome, Edge, Safari)
- Check browser permissions for audio
- Some browsers may require HTTPS for speech synthesis

### MongoDB Connection
If MongoDB is not running, the app will still work but won't save scan history. To use MongoDB:
1. Install MongoDB locally or use MongoDB Atlas
2. Update `backend/.env` with `MONGO_URL=mongodb://localhost:27017`

## Environment Variables

Create `backend/.env` (optional - app works without it):
```
OPENWEATHER_API_KEY=your_key_here
GOOGLE_TRANSLATE_API_KEY=your_key_here
MONGO_URL=mongodb://localhost:27017
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=your_key_here
ENABLE_STUB_PREDICTIONS=true
```

Create `frontend/.env` (optional):
```
VITE_API_BASE_URL=http://localhost:8001/api
```

## Testing

1. Open `http://localhost:5173` in browser
2. Select language (English/Hindi/Kannada)
3. Upload a leaf image
4. Select crop type
5. Click "Detect disease"
6. Listen to voice response (🔊 button)
7. Try chat assistant in your language
8. Test voice playback on all messages

## Notes

- Backend uses stub predictions if TensorFlow model is not available (works fine for testing)
- Voice assistant uses browser's built-in text-to-speech
- All three languages are fully supported with proper translations
- Image validation prevents common upload errors

