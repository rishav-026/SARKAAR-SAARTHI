# Demo Script - Run Everything

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting Sarkaar Saathi Demo" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Start Docker services
Write-Host "`nStarting Docker services..." -ForegroundColor Yellow
docker-compose up -d

Start-Sleep -Seconds 10

# Seed database
Write-Host "`nSeeding database..." -ForegroundColor Yellow
.\scripts\seed_db.ps1

# Test API
Write-Host "`nTesting API..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
Write-Host "Health Check: $($response.status)" -ForegroundColor Green

Write-Host "`n================================" -ForegroundColor Green
Write-Host "Demo Started Successfully!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host "`nAccess the application at:" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor White
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "`nTo stop: docker-compose down" -ForegroundColor Yellow
