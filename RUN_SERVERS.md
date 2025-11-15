# How to Run CropGenius Servers

## Quick Start Options

### Option 1: Start Both Servers Automatically (Recommended)
Run this command in PowerShell from the project root:

```powershell
.\start-all.ps1
```

This will open **two separate PowerShell windows** - one for backend and one for frontend.

### Option 2: Start Both in Current Window (Background Jobs)
Run this command in PowerShell:

```powershell
.\start-dev.ps1
```

This starts both servers as background jobs in the current window. Use `Receive-Job` to view logs.

### Option 3: Start Servers Separately

**Backend only:**
```powershell
.\start-backend.ps1
```

**Frontend only:**
```powershell
.\start-frontend.ps1
```

## Manual Commands

If you prefer to run manually:

### Backend (Terminal 1)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend (Terminal 2)
```powershell
cd frontend
npm install
npm run dev
```

## Access Points

Once running:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Stopping Servers

- **Separate windows**: Close the PowerShell windows or press `Ctrl+C`
- **Background jobs**: Use `Stop-Job` and `Remove-Job` commands shown in the script output

