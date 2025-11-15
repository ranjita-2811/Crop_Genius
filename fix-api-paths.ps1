# Fix API Path Issues
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Fixing API Endpoint Paths" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "The issue: API paths mismatch between frontend and backend" -ForegroundColor Yellow
Write-Host ""
Write-Host "Backend routes are registered at:" -ForegroundColor Cyan
Write-Host "  /api/predict" -ForegroundColor White
Write-Host "  /api/chat" -ForegroundColor White
Write-Host "  /api/weather" -ForegroundColor White
Write-Host ""
Write-Host "Testing correct endpoints..." -ForegroundColor Yellow
Write-Host ""

$baseUrl = "http://localhost:8000"

# Test correct endpoints
Write-Host "[1] Testing /api/predict/status..." -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/predict/status" -Method Get -ErrorAction Stop
    Write-Host "  ✓ Works! Response:" -ForegroundColor Green
    $response | ConvertTo-Json | Write-Host -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "  Details: $responseBody" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "[2] Testing /api/chat..." -ForegroundColor Cyan
try {
    $body = @{
        language = "en"
        message = "Hello"
        crop_type = "Tomato"
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "$baseUrl/api/chat" -Method Post -Body $body -ContentType "application/json" -ErrorAction Stop
    Write-Host "  ✓ Works! Response:" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 3 | Write-Host -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "  Details: $responseBody" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "[3] Testing /api/weather..." -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/weather?lat=12.9716&lon=77.5946" -Method Get -ErrorAction Stop
    Write-Host "  ✓ Works! Response:" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 3 | Write-Host -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "  Details: $responseBody" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Correct API Endpoints:" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "GET  $baseUrl/api/predict/status" -ForegroundColor White
Write-Host "POST $baseUrl/api/predict?lang=en" -ForegroundColor White
Write-Host "POST $baseUrl/api/chat" -ForegroundColor White
Write-Host "GET  $baseUrl/api/weather?lat=12.9716&lon=77.5946" -ForegroundColor White
Write-Host ""
Write-Host "Note: Use /api (not /api/v1)" -ForegroundColor Yellow
Write-Host ""


