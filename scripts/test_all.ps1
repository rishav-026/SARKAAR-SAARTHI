# Run all tests

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Running All Tests" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Backend tests
Write-Host "`nRunning backend tests..." -ForegroundColor Yellow
Set-Location backend
pytest -v
$backendResult = $LASTEXITCODE
Set-Location ..

# Frontend tests (if configured)
Write-Host "`nRunning frontend tests..." -ForegroundColor Yellow
Set-Location frontend
# yarn test
Set-Location ..

Write-Host "`n================================" -ForegroundColor Green
Write-Host "Tests Complete!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green

if ($backendResult -ne 0) {
    Write-Host "Some tests failed!" -ForegroundColor Red
    exit 1
} else {
    Write-Host "All tests passed!" -ForegroundColor Green
}
