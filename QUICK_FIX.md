# Quick Fix for "Site Can't Reach" Error

## The Problem
The backend server is failing to start due to:
1. **Motor/PyMongo version incompatibility** - causing import errors
2. **MongoDB connection blocking startup** - server won't start if MongoDB isn't available

## Solution

### Step 1: Fix Dependencies (Run in PowerShell)

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip uninstall motor pymongo -y
pip install motor==3.5.0 "pymongo>=4.6.0,<5.0.0"
```

### Step 2: Test the Fix

```powershell
python -c "from app.main import app; print('✓ App loads successfully!')"
```

If you see "✓ App loads successfully!", proceed to Step 3.

### Step 3: Start the Server

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 4: Test in Browser

Open: http://localhost:8000/docs

You should see the FastAPI documentation page.

## What Was Fixed

1. ✅ **Made MongoDB optional** - Server starts even if MongoDB isn't running
2. ✅ **Fixed Motor/PyMongo compatibility** - Added proper version constraints
3. ✅ **Made dataset loading non-blocking** - Server starts even if dataset fails to load
4. ✅ **Better error handling** - All errors are logged but don't crash the server

## Alternative: Use Debug Script

If you still have issues, use the debug script:

```powershell
cd backend
.\start-server-debug.ps1
```

This will show detailed error messages and help diagnose the problem.


