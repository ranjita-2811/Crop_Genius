# Test API Endpoints Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Testing CropGenius API Endpoints" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:8000"

Write-Host "Testing endpoints..." -ForegroundColor Yellow
Write-Host ""

# Test 1: Root endpoint
Write-Host "[1] Testing root endpoint..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "$baseUrl/" -Method Get -ErrorAction Stop
    Write-Host "  ✓ Root endpoint works" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Root endpoint failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: API docs
Write-Host "[2] Testing API docs..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "$baseUrl/docs" -Method Get -ErrorAction Stop
    Write-Host "  ✓ API docs available" -ForegroundColor Green
} catch {
    Write-Host "  ✗ API docs failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 3: Predict status endpoint
Write-Host "[3] Testing /api/predict/status..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "$baseUrl/api/predict/status" -Method Get -ErrorAction Stop
    Write-Host "  ✓ Predict status works" -ForegroundColor Green
    Write-Host "  Response: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Predict status failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "  Error details: $responseBody" -ForegroundColor Yellow
    }
}

# Test 4: Chat endpoint (POST)
Write-Host "[4] Testing /api/chat..." -ForegroundColor Cyan
try {
    $body = @{
        language = "en"
        message = "Hello"
        crop_type = "Tomato"
    } | ConvertTo-Json
    
    $response = Invoke-WebRequest -Uri "$baseUrl/api/chat" -Method Post -Body $body -ContentType "application/json" -ErrorAction Stop
    Write-Host "  ✓ Chat endpoint works" -ForegroundColor Green
    Write-Host "  Response: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Chat endpoint failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "  Error details: $responseBody" -ForegroundColor Yellow
    }
}

# Test 5: Weather endpoint
Write-Host "[5] Testing /api/weather..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "$baseUrl/api/weather?lat=12.9716&lon=77.5946" -Method Get -ErrorAction Stop
    Write-Host "  ✓ Weather endpoint works" -ForegroundColor Green
    Write-Host "  Response: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Weather endpoint failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "  Error details: $responseBody" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Test Complete" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Correct endpoint URLs:" -ForegroundColor Yellow
Write-Host "  Predict: $baseUrl/api/predict" -ForegroundColor White
Write-Host "  Chat:    $baseUrl/api/chat" -ForegroundColor White
Write-Host "  Weather: $baseUrl/api/weather" -ForegroundColor White
Write-Host "  Docs:    $baseUrl/docs" -ForegroundColor White
Write-Host ""


