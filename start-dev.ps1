# CropGenius - Start Both Servers in Current Window (Using Jobs)
# This script starts both servers as background jobs in the current PowerShell window

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CropGenius - Starting All Services" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$scriptRoot = $PSScriptRoot

# Function to start backend
function Start-Backend {
    Set-Location -Path "$scriptRoot\backend"
    
    # Activate virtual environment
    if (Test-Path ".venv\Scripts\Activate.ps1") {
        .\.venv\Scripts\Activate.ps1
    } else {
        Write-Host "Creating virtual environment..." -ForegroundColor Yellow
        python -m venv .venv
        .\.venv\Scripts\Activate.ps1
        Write-Host "Installing dependencies..." -ForegroundColor Yellow
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    }
    
    # Check port
    $portInUse = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
    if ($portInUse) {
        $port = 8001
    } else {
        $port = 8000
    }
    
    Write-Host "[Backend] Starting on port $port..." -ForegroundColor Green
    python -m uvicorn app.main:app --host 0.0.0.0 --port $port --reload
}

# Function to start frontend
function Start-Frontend {
    Set-Location -Path "$scriptRoot\frontend"
    
    # Check if node_modules exists
    if (-not (Test-Path "node_modules")) {
        Write-Host "[Frontend] Installing dependencies..." -ForegroundColor Yellow
        npm install
    }
    
    Write-Host "[Frontend] Starting Vite dev server..." -ForegroundColor Green
    npm run dev
}

# Start backend as a job
Write-Host "Starting Backend as background job..." -ForegroundColor Yellow
$backendJob = Start-Job -ScriptBlock ${function:Start-Backend}

# Wait a moment
Start-Sleep -Seconds 2

# Start frontend as a job
Write-Host "Starting Frontend as background job..." -ForegroundColor Yellow
$frontendJob = Start-Job -ScriptBlock ${function:Start-Frontend}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Servers are starting in background..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "To view logs, use:" -ForegroundColor Yellow
Write-Host "  Receive-Job -Id $($backendJob.Id)   # Backend logs" -ForegroundColor Gray
Write-Host "  Receive-Job -Id $($frontendJob.Id)  # Frontend logs" -ForegroundColor Gray
Write-Host ""
Write-Host "To stop servers, use:" -ForegroundColor Yellow
Write-Host "  Stop-Job -Id $($backendJob.Id),$($frontendJob.Id)" -ForegroundColor Gray
Write-Host "  Remove-Job -Id $($backendJob.Id),$($frontendJob.Id)" -ForegroundColor Gray
Write-Host ""
Write-Host "Or press Ctrl+C to stop and cleanup..." -ForegroundColor Yellow
Write-Host ""

# Wait for user interrupt
try {
    while ($true) {
        Start-Sleep -Seconds 1
        
        # Check if jobs are still running
        $backendStatus = Get-Job -Id $backendJob.Id
        $frontendStatus = Get-Job -Id $frontendJob.Id
        
        if ($backendStatus.State -eq "Failed" -or $frontendStatus.State -eq "Failed") {
            Write-Host "One or more servers failed to start!" -ForegroundColor Red
            Receive-Job -Id $backendJob.Id, $frontendJob.Id
            break
        }
    }
} catch {
    Write-Host "`nStopping servers..." -ForegroundColor Yellow
    Stop-Job -Id $backendJob.Id, $frontendJob.Id -ErrorAction SilentlyContinue
    Remove-Job -Id $backendJob.Id, $frontendJob.Id -ErrorAction SilentlyContinue
    Write-Host "Servers stopped." -ForegroundColor Green
}

