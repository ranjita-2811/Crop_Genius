# CropGenius Backend Startup Script
Write-Host "Starting CropGenius Backend..." -ForegroundColor Green

# Navigate to backend directory
Set-Location -Path "$PSScriptRoot\backend"

# Activate virtual environment
if (Test-Path ".venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    .\.venv\Scripts\Activate.ps1
} else {
    Write-Host "Virtual environment not found. Creating one..." -ForegroundColor Yellow
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    python -m pip install --upgrade pip
    pip install -r requirements.txt
}

# Check if port 8000 is in use
$portInUse = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($portInUse) {
    Write-Host "Port 8000 is already in use. Trying port 8001..." -ForegroundColor Yellow
    $port = 8001
} else {
    $port = 8000
}

Write-Host "Starting FastAPI server on port $port..." -ForegroundColor Green
Write-Host "API will be available at: http://localhost:$port" -ForegroundColor Cyan
Write-Host "API docs at: http://localhost:$port/docs" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the server with reload for development
python -m uvicorn app.main:app --host 0.0.0.0 --port $port --reload

