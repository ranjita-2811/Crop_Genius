# CropGenius - Start Both Backend and Frontend in Current Window
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CropGenius - Starting All Services" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$scriptRoot = $PSScriptRoot

# Function to start backend
function Start-BackendJob {
    $backendPath = Join-Path $scriptRoot "backend"
    Set-Location -Path $backendPath
    
    # Activate virtual environment
    if (Test-Path ".venv\Scripts\Activate.ps1") {
        .\.venv\Scripts\Activate.ps1
    } else {
        Write-Host "[Backend] Creating virtual environment..." -ForegroundColor Yellow
        python -m venv .venv
        .\.venv\Scripts\Activate.ps1
        Write-Host "[Backend] Installing dependencies..." -ForegroundColor Yellow
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    }
    
    # Check port
    $portInUse = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
    if ($portInUse) {
        $port = 8001
        Write-Host "[Backend] Port 8000 in use, using 8001" -ForegroundColor Yellow
    } else {
        $port = 8000
    }
    
    Write-Host "[Backend] Starting on port $port..." -ForegroundColor Green
    python -m uvicorn app.main:app --host 0.0.0.0 --port $port --reload
}

# Function to start frontend
function Start-FrontendJob {
    $frontendPath = Join-Path $scriptRoot "frontend"
    Set-Location -Path $frontendPath
    
    if (-not (Test-Path "node_modules")) {
        Write-Host "[Frontend] Installing dependencies..." -ForegroundColor Yellow
        npm install
    }
    
    Write-Host "[Frontend] Starting Vite dev server..." -ForegroundColor Green
    npm run dev
}

# Start backend in background
Write-Host "Starting Backend..." -ForegroundColor Yellow
$backendJob = Start-Job -ScriptBlock ${function:Start-BackendJob} -Name "CropGenius-Backend"

# Wait a moment
Start-Sleep -Seconds 3

# Start frontend in background
Write-Host "Starting Frontend..." -ForegroundColor Yellow
$frontendJob = Start-Job -ScriptBlock ${function:Start-FrontendJob} -Name "CropGenius-Frontend"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Servers Starting..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "Viewing logs (press Ctrl+C to stop all servers)..." -ForegroundColor Yellow
Write-Host ""

# Function to display logs
function Show-Logs {
    while ($true) {
        Clear-Host
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "  CropGenius - Server Logs" -ForegroundColor Green
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host ""
        
        Write-Host "--- Backend Logs ---" -ForegroundColor Yellow
        $backendOutput = Receive-Job -Job $backendJob -ErrorAction SilentlyContinue
        if ($backendOutput) {
            $backendOutput | Select-Object -Last 10 | ForEach-Object { Write-Host "[Backend] $_" -ForegroundColor White }
        } else {
            Write-Host "[Backend] Starting..." -ForegroundColor Gray
        }
        
        Write-Host ""
        Write-Host "--- Frontend Logs ---" -ForegroundColor Yellow
        $frontendOutput = Receive-Job -Job $frontendJob -ErrorAction SilentlyContinue
        if ($frontendOutput) {
            $frontendOutput | Select-Object -Last 10 | ForEach-Object { Write-Host "[Frontend] $_" -ForegroundColor White }
        } else {
            Write-Host "[Frontend] Starting..." -ForegroundColor Gray
        }
        
        Write-Host ""
        Write-Host "Press Ctrl+C to stop all servers" -ForegroundColor Yellow
        
        Start-Sleep -Seconds 2
    }
}

# Handle Ctrl+C
$null = Register-EngineEvent PowerShell.Exiting -Action {
    Write-Host "`nStopping servers..." -ForegroundColor Yellow
    Stop-Job -Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
    Remove-Job -Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
}

try {
    # Show logs in a loop
    while ($true) {
        # Check job status
        $backendStatus = Get-Job -Id $backendJob.Id -ErrorAction SilentlyContinue
        $frontendStatus = Get-Job -Id $frontendJob.Id -ErrorAction SilentlyContinue
        
        if ($backendStatus -and $backendStatus.State -eq "Failed") {
            Write-Host "[Backend] Job failed!" -ForegroundColor Red
            Receive-Job -Job $backendJob
            break
        }
        
        if ($frontendStatus -and $frontendStatus.State -eq "Failed") {
            Write-Host "[Frontend] Job failed!" -ForegroundColor Red
            Receive-Job -Job $frontendJob
            break
        }
        
        # Show recent logs
        $backendLogs = Receive-Job -Job $backendJob -ErrorAction SilentlyContinue | Select-Object -Last 3
        $frontendLogs = Receive-Job -Job $frontendJob -ErrorAction SilentlyContinue | Select-Object -Last 3
        
        if ($backendLogs) {
            $backendLogs | ForEach-Object { Write-Host "[Backend] $_" -ForegroundColor Cyan }
        }
        if ($frontendLogs) {
            $frontendLogs | ForEach-Object { Write-Host "[Frontend] $_" -ForegroundColor Magenta }
        }
        
        Start-Sleep -Seconds 1
    }
}
catch {
    Write-Host "`nStopping servers..." -ForegroundColor Yellow
    Stop-Job -Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
    Remove-Job -Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
    Write-Host "Servers stopped." -ForegroundColor Green
}


