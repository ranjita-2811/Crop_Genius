# Fix Backend Dependencies

The backend has a Motor/PyMongo compatibility issue. Follow these steps:

## Step 1: Reinstall Dependencies

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip uninstall motor pymongo -y
pip install motor==3.5.0 pymongo>=4.6.0,<5.0.0
```

Or reinstall all dependencies:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## Step 2: Test Import

```powershell
python -c "from app.main import app; print('Success!')"
```

## Step 3: Start Server

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Alternative: Use Debug Script

```powershell
.\start-server-debug.ps1
```

This script will:
- Check for issues
- Show detailed error messages
- Help diagnose problems


