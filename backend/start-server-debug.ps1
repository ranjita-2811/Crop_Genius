# CropGenius Backend - Debug Startup Script
# This script helps diagnose startup issues

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CropGenius Backend - Debug Mode" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to backend directory
Set-Location -Path "$PSScriptRoot"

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

Write-Host ""
Write-Host "Checking Python imports..." -ForegroundColor Yellow
python -c "import sys; print(f'Python: {sys.version}')"
python -c "import fastapi; print(f'FastAPI: {fastapi.__version__}')"
python -c "import uvicorn; print(f'Uvicorn: {uvicorn.__version__}')"

Write-Host ""
Write-Host "Testing app import..." -ForegroundColor Yellow
try {
    python -c "from app.main import app; print('✓ App imported successfully')"
} catch {
    Write-Host "✗ App import failed!" -ForegroundColor Red
    Write-Host "Error details:" -ForegroundColor Red
    python -c "from app.main import app" 2>&1
    exit 1
}

Write-Host ""
Write-Host "Checking port availability..." -ForegroundColor Yellow
$portInUse = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($portInUse) {
    Write-Host "⚠ Port 8000 is already in use!" -ForegroundColor Yellow
    Write-Host "Process using port 8000:" -ForegroundColor Yellow
    $pid = ($portInUse | Select-Object -First 1).OwningProcess
    Get-Process -Id $pid | Format-Table Id, ProcessName, Path
    $choice = Read-Host "Do you want to kill this process? (y/n)"
    if ($choice -eq 'y') {
        Stop-Process -Id $pid -Force
        Write-Host "Process killed." -ForegroundColor Green
    } else {
        Write-Host "Using port 8001 instead..." -ForegroundColor Yellow
        $port = 8001
    }
} else {
    $port = 8000
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Starting FastAPI server..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Server will be available at:" -ForegroundColor Cyan
Write-Host "  http://localhost:$port" -ForegroundColor White
Write-Host "  http://localhost:$port/docs" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the server with verbose output
python -m uvicorn app.main:app --host 0.0.0.0 --port $port --reload --log-level debug


