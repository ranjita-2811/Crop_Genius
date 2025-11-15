Write-Host "🌱 Starting Crop Genius..."

Start-Process powershell -ArgumentList "cd backend; .\.venv\Scripts\Activate.ps1; python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

Start-Process powershell -ArgumentList "cd frontend; npm run dev"

Write-Host "Backend → http://localhost:8000"
Write-Host "Frontend → http://localhost:5173"

