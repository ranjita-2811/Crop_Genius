# CropGenius Testing Checklist

Complete this checklist to verify all features are working correctly.

## ✅ Pre-Flight Checks

- [ ] Backend running on http://localhost:8000
  - Verify: `curl http://localhost:8000/api/predict/status`
  - Should return: `{"status": "ready", "dataset_loaded": true, "dataset_size": ...}`

- [ ] Frontend running on http://localhost:5173
  - Verify: Can open http://localhost:5173 in browser without 404

- [ ] Database (MongoDB) running
  - Verify: Can see logs about MongoDB connection in backend

- [ ] Dataset loaded
  - Verify: `curl http://localhost:8000/api/predict/status` shows `dataset_loaded: true`

## 🌍 Multilingual UI Tests

### Language Toggle
- [ ] **English Toggle**
  - Click English button at top
  - Page title: "Diagnose crop diseases in minutes"
  - Section 1: "1. Upload leaf photo"
  - Button text: "Detect disease"

- [ ] **Kannada Toggle**
  - Click ಕನ್ನಡ button
  - All text changes to Kannada
  - Page title: "ಕ್ರಾಪ್ ರೋಗ ನಿರ್ಣಯ ಮಿನಿಟುಗಳಲ್ಲಿ"
  - Chat placeholder: "ಸಮಸ್ಯೆಯನ್ನು ವರ್ಣಿಸಿ..."

- [ ] **Hindi Toggle**
  - Click हिन्दी button
  - All text changes to Hindi
  - Page title: "कुछ ही मिनटों में फसल के रोगों का निदान करें"
  - Button text translates

### Toast Messages
- [ ] English: Click "Detect" without image → "Upload a leaf image first"
- [ ] Switch to Kannada, click again → Message in Kannada
- [ ] Switch to Hindi, click again → Message in Hindi

## 📤 Image Upload & Prediction Tests

### Test 1: Valid Image Upload (English)
- [ ] Set language to English
- [ ] Upload a valid JPG/PNG image
- [ ] Select "Tomato" crop
- [ ] Click "Detect disease"
- [ ] Verify:
  - No error appears
  - Result section shows disease label
  - Confidence percentage displays (0-100%)
  - Explanation text appears
  - Treatment steps show in list format

### Test 2: Kannada Prediction
- [ ] Set language to Kannada
- [ ] Upload different leaf image
- [ ] Click "Detect disease"
- [ ] Verify:
  - Response appears (may still be in English if no translation available)
  - Confidence shows correctly
  - Chat history shows prediction

### Test 3: Hindi Prediction
- [ ] Set language to Hindi
- [ ] Upload third leaf image
- [ ] Click "Detect disease"
- [ ] Verify:
  - Response appears
  - Prediction stored in history
  - Can play audio of result (if text-to-speech supported)

### Test 4: Error Handling
- [ ] Try uploading non-image file (TXT, PDF, etc.)
  - Should show: "Invalid file type"
  
- [ ] Try uploading corrupted image
  - Should show: "Invalid image" error

- [ ] Upload with empty crop/location fields
  - Should work (these are optional)

## 🔊 Text-to-Speech Tests

### Test 1: Listen to Predictions (English)
- [ ] Make a prediction
- [ ] In "Latest result" section, click 🔊 Listen
- [ ] Verify: Audio plays in English

### Test 2: Listen in Kannada
- [ ] Switch to Kannada
- [ ] Make prediction
- [ ] Click 🔊 Listen
- [ ] Verify: Audio plays in Kannada accent

### Test 3: Listen in Hindi
- [ ] Switch to Hindi
- [ ] Make prediction
- [ ] Click 🔊 Listen
- [ ] Verify: Audio plays in Hindi accent

### Test 4: Stop Button
- [ ] During audio playback, click 🔇 Stop Voice
- [ ] Verify: Audio stops immediately

## 💬 AI Assistant Tests

### Test 1: English Chat
- [ ] Set language to English
- [ ] In section 4, type: "What causes leaf spots?"
- [ ] Click "Ask"
- [ ] Verify:
  - Question appears in chat history
  - Assistant response appears below
  - Response is in English

### Test 2: Kannada Chat
- [ ] Switch to Kannada
- [ ] Type in Kannada: "ಎಲೆಯ ಸ್ಫೋಟ ಏನು?"
- [ ] Click "Ask" (ಪ್ರಶ್ನೆ ಮಾಡಿ)
- [ ] Verify:
  - Question shows in Kannada
  - Assistant responds
  - Response language is appropriate

### Test 3: Hindi Chat
- [ ] Switch to Hindi
- [ ] Type: "पत्ती धब्बों का कारण क्या है?"
- [ ] Click "पूछें"
- [ ] Verify:
  - Interaction works
  - Both user and assistant messages appear

### Test 4: Chat History
- [ ] Make 3-4 predictions and ask questions
- [ ] Verify chat history shows all messages
- [ ] Each message has timestamp
- [ ] Click 🔊 on assistant responses → Audio plays

## 🌡️ Removed Features Verification

- [ ] **No Weather Section**
  - Verify section "3. Weather tracker" is completely removed
  - No "Sync weather" button visible
  - No weather chart appears
  
- [ ] **No Weather State**
  - Upload image and make prediction
  - Verify no weather data in response
  - No weather-related errors in console

## 📍 Location & Metadata Tests

### Test 1: Manual Location Entry
- [ ] Enter latitude: 12.9716
- [ ] Enter longitude: 77.5946
- [ ] Upload image and predict
- [ ] Verify: Prediction works without weather dependency

### Test 2: Geolocation
- [ ] Click "Use my location" (if geolocation enabled)
- [ ] Allow browser permission
- [ ] Verify: Latitude and longitude auto-fill
- [ ] Make prediction without weather

## 🔄 API Integration Tests

### Test 1: Predict Endpoint (cURL)
```bash
curl -X POST http://localhost:8000/api/predict?lang=en \
  -F "file=@leaf.jpg" \
  -F "crop=Tomato"
```
Verify response:
```json
{
  "label": "...",
  "confidence": 0.85,
  "explanation": "...",
  "treatment_steps": [...],
  "fertilizer_advice": "...",
  "irrigation_advice": "...",
  "safety_notes": "...",
  "language": "en"
}
```

### Test 2: Different Languages
```bash
curl ... ?lang=kn  # Kannada
curl ... ?lang=hi  # Hindi
```
Verify: Response includes correct language field

### Test 3: Status Endpoint
```bash
curl http://localhost:8000/api/predict/status
```
Verify: Returns dataset info

## 🗄️ Database Tests

### Verify Data Stored
- [ ] Open MongoDB client (Compass or mongosh)
- [ ] Database: `cropgenius`
- [ ] Collection: `scans`
- [ ] Should have documents with predictions made

### Verify Schema
Each document should have:
- [ ] `created_at`: timestamp
- [ ] `file_name`: original image name
- [ ] `crop_type`: selected crop
- [ ] `language`: selected language
- [ ] `result`: prediction object with label, confidence, etc.

## 🚨 Error Handling Tests

### Test 1: Backend Offline
- [ ] Stop backend server
- [ ] Try uploading image
- [ ] Verify: Error message appears (connection refused, timeout)
- [ ] Restart backend

### Test 2: Invalid Request
- [ ] Try uploading with Content-Type: text/plain
- [ ] Verify: 400 Bad Request response

### Test 3: Large File
- [ ] Try uploading 10MB+ image
- [ ] Verify: Proper error handling

### Test 4: Network Error Recovery
- [ ] Slow network simulation (DevTools)
- [ ] Upload image during simulated delay
- [ ] Verify: Request timeout or completes gracefully

## 📊 Performance Tests

### Test 1: Prediction Speed
- [ ] Upload image
- [ ] Record time from click to result
- [ ] Should be < 1 second
- [ ] Repeat 5 times, record average

### Test 2: Language Toggle Speed
- [ ] Toggle between languages 5 times
- [ ] Should be instant (< 100ms)
- [ ] No flicker or loading indicator

### Test 3: Multiple Predictions
- [ ] Make 10 predictions in sequence
- [ ] Verify no performance degradation
- [ ] All results accurate

## 🎨 UI/UX Tests

### Visual Consistency
- [ ] All buttons have consistent styling
- [ ] Text is readable in all languages
- [ ] No text overflow or truncation
- [ ] Images display correctly
- [ ] Colors are consistent with branding

### Responsive Design
- [ ] Test on desktop (1920x1080)
- [ ] Test on tablet (iPad size)
- [ ] Test on mobile (iPhone size)
- [ ] All elements remain accessible

### Browser Compatibility
- [ ] Chrome/Chromium: ✅ Should work
- [ ] Firefox: ✅ Should work
- [ ] Safari: ✅ Should work (if TTS supported)
- [ ] Edge: ✅ Should work

## 📋 Final Verification

### Before Production
- [ ] All tests above pass
- [ ] No console errors (F12 DevTools)
- [ ] No console warnings related to missing translations
- [ ] Backend logs show clean startup (no errors)
- [ ] Database connection successful
- [ ] Dataset loaded successfully (100+ items)

### Performance Metrics
- [ ] Image prediction: < 500ms
- [ ] Page load: < 2s
- [ ] Language toggle: < 100ms
- [ ] Chat response: < 2s

### Documentation
- [ ] README updated
- [ ] QUICK_START.md reviewed
- [ ] IMPLEMENTATION_COMPLETE.md complete
- [ ] API endpoints documented

## 🎉 Sign-Off

**Tester Name:** _________________  
**Date:** _________________  
**All Tests Passed:** ☐ Yes ☐ No  

**Notes:**
```
[Space for any issues found]
```

---

**If any tests fail, check:**
1. Backend logs for errors
2. Browser console (F12) for JavaScript errors
3. Network tab for failed requests
4. MongoDB for data persistence
5. Dataset file exists at `backend/dataset/tomato_dataset.json`

For detailed debugging, see `IMPLEMENTATION_COMPLETE.md` Troubleshooting section.
