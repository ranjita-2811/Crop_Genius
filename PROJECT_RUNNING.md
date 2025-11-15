## CropGenius - Project Running

Both servers are now running successfully!

### 🚀 Running Servers

**Backend (FastAPI):**
- URL: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Status Endpoint: http://localhost:8000/api/predict/status

**Frontend (Vite + React):**
- URL: http://localhost:5173
- Dev Mode: With hot reload enabled

---

## ✅ Testing Checklist

### 1. Frontend Language Toggle
- [ ] Open http://localhost:5173
- [ ] Click on "English", "ಕನ್ನಡ", "हिन्दी" buttons
- [ ] Verify all UI text changes language
- [ ] Check that translations appear in:
  - Title and subtitle
  - All section headers
  - All button labels
  - Input placeholders
  - Error/success messages

### 2. File Upload & Prediction
- [ ] Upload a test image (JPG/PNG)
- [ ] Select a crop type (Tomato, Potato, etc.)
- [ ] Click "Detect disease" button
- [ ] Verify response appears in "2. Latest result" section
- [ ] Check that:
  - Disease label displays
  - Confidence percentage shows
  - Explanation text appears
  - Treatment steps list displays

### 3. Multilingual Predictions
- [ ] Switch language to Kannada
- [ ] Upload image and detect disease
- [ ] Switch language to Hindi
- [ ] Upload image and detect disease
- [ ] Verify prediction results are consistent

### 4. Voice Assistant
- [ ] Detect a disease
- [ ] Click the "🔊 Listen" button in results
- [ ] Verify text-to-speech plays in current language
- [ ] Click "🔇 Stop" to stop playback

### 5. Chat Assistant
- [ ] Type a question in the chat box (e.g., "What fertilizer should I use?")
- [ ] Click "Ask" button
- [ ] Verify response appears in chat history
- [ ] Test in different languages

### 6. Weather (Optional)
- [ ] Enter latitude and longitude manually
- [ ] Click "Sync weather" button (if weather endpoint available)
- [ ] Verify no errors appear

---

## 📡 API Testing

Test the predict endpoint directly:

```bash
# Test predict endpoint with curl (Windows PowerShell)
$file = "C:\path\to\test-image.jpg"
$form = @{
  file = Get-Item $file
  crop = "Tomato"
  latitude = "15.3173"
  longitude = "75.7139"
}

Invoke-WebRequest -Uri "http://localhost:8000/api/predict?lang=en" `
  -Method POST -Form $form
```

Or use Postman:
1. POST http://localhost:8000/api/predict?lang=en
2. Body: form-data
3. Add: file (image), crop (Tomato), latitude, longitude
4. Send

---

## 🐛 Troubleshooting

### Backend Issues

**Error: "ModuleNotFoundError"**
- Make sure you're in the project root: `cd c:\Users\RSGod\Desktop\crop_genius`
- Run: `python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000`

**Error: "ImportError: cannot import name '_QUERY_OPTIONS'"**
- Motor/PyMongo version issue
- Already fixed in requirements.txt

**Port 8000 already in use**
- Kill process: `netstat -ano | findstr :8000` then `taskkill /PID <PID> /F`
- Or change port: `uvicorn backend.app.main:app --port 8001`

### Frontend Issues

**Error: "API not responding"**
- Check backend is running on http://localhost:8000
- Check CORS is enabled (already configured in backend)
- Browser console for specific errors

**Images not loading in upload**
- Verify browser file API support
- Check file size (should be under 5MB)

---

## 📁 Project Structure

```
crop_genius/
├── backend/
│   ├── app/
│   │   ├── main.py                 (FastAPI app)
│   │   ├── config.py               (Settings)
│   │   ├── routers/
│   │   │   ├── predict.py          (NEW: Image prediction)
│   │   │   ├── chat.py
│   │   │   └── weather.py
│   │   ├── ml/
│   │   │   ├── dataset_loader.py   (NEW: Dataset loading)
│   │   │   └── model.py
│   │   └── services/
│   │       ├── assistant.py
│   │       └── translate.py
│   ├── dataset/
│   │   └── tomato_dataset.json     (Dataset)
│   └── requirements.txt            (UPDATED: Added imagehash)
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx                 (UPDATED: Removed weather, added i18n)
│   │   ├── main.jsx                (UPDATED: Added LanguageProvider)
│   │   ├── i18n/
│   │   │   ├── en.json             (NEW: English translations)
│   │   │   ├── kn.json             (NEW: Kannada translations)
│   │   │   ├── hi.json             (NEW: Hindi translations)
│   │   │   └── index.js            (NEW: i18n helper)
│   │   └── contexts/
│   │       └── LanguageContext.jsx (NEW: Language state)
│   └── package.json
```

---

## 🎯 Key Features Implemented

✅ **Multilingual UI** (English / Kannada / Hindi)
✅ **Image Upload & Disease Detection** (using image hashing)
✅ **Language-aware Responses**
✅ **Text-to-Speech** (in selected language)
✅ **Chat Assistant** (with language support)
✅ **Weather Removal** (from landing page)
✅ **Fast Detection** (image hash comparison)
✅ **Error Handling** (user-friendly messages)

---

## 🚀 Next Steps (Optional)

1. **Database:** Set up MongoDB locally or in cloud for persistent storage
2. **Embeddings:** Implement ResNet50 embeddings for more accurate detection
3. **Images:** Add actual crop disease images to dataset/images/
4. **Deployment:** Deploy to cloud (AWS/GCP/Azure)
5. **Mobile:** Build mobile app with React Native

---

## 📞 Quick Commands

### Start Both Servers (from project root)

**Terminal 1 - Backend:**
```powershell
cd c:\Users\RSGod\Desktop\crop_genius
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Frontend:**
```powershell
cd c:\Users\RSGod\Desktop\crop_genius\frontend
npm run dev
```

### Install/Update Packages

**Backend:**
```powershell
cd backend
python -m pip install -r requirements.txt
```

**Frontend:**
```powershell
cd frontend
npm install
```

---

**Project Ready! 🎉**

Access the app at: **http://localhost:5173**
