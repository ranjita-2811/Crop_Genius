# Fix App.jsx Issues
$file = "frontend\src\App.jsx"
Write-Host "Fixing App.jsx..." -ForegroundColor Yellow

$content = Get-Content $file -Raw

# Fix 1: Replace onKeyPress with onKeyDown (deprecated API)
$content = $content -replace 'onKeyPress=', 'onKeyDown='

# Fix 2: Improve chat history map key
$content = $content -replace 'chatHistory\.map\(\(msg\) =>', 'chatHistory.map((msg, index) =>'
$content = $content -replace 'key=\{msg\.timestamp \+ msg\.role\}', 'key={`${msg.timestamp}-${msg.role}-${index}`}'

$content | Set-Content $file

Write-Host "Fixed:" -ForegroundColor Green
Write-Host "  - Changed onKeyPress to onKeyDown (deprecated API)" -ForegroundColor White
Write-Host "  - Improved chat history map keys with index" -ForegroundColor White
Write-Host "Done!" -ForegroundColor Green


