# CropGenius API Endpoints Guide

## ✅ Correct Endpoints (Fixed)

All endpoints use `/api` prefix (NOT `/api/v1`):

### 1. Predict Endpoint
```powershell
# Check status
Invoke-RestMethod -Uri "http://localhost:8000/api/predict/status" -Method Get

# Upload image (POST with FormData)
# Use Postman or frontend for this - requires multipart/form-data
```

### 2. Chat Endpoint
```powershell
$body = @{
    language = "en"
    message = "Hello, what should I do?"
    crop_type = "Tomato"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/chat" -Method Post -Body $body -ContentType "application/json"
```

### 3. Weather Endpoint
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/weather?lat=12.9716&lon=77.5946" -Method Get
```

## ❌ Wrong Endpoints (Don't Use)

- ~~`/api/v1/predict`~~ → Use `/api/predict`
- ~~`/api/v1/chat`~~ → Use `/api/chat`
- ~~`/api/v1/weather`~~ → Use `/api/weather`

## Quick Test Script

Run this to test all endpoints:
```powershell
.\fix-api-paths.ps1
```

## What Was Fixed

1. ✅ Backend `main.py` - Now uses `settings.api_v1_prefix` (which is `/api`)
2. ✅ Frontend `App.jsx` - Changed from `/api/v1` to `/api`

## Restart Required

After these changes, **restart your backend server** for changes to take effect:

```powershell
# Stop the current server (Ctrl+C in the backend window)
# Then restart:
cd backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

