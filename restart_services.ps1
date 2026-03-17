# Restart services with new n8n cloud configuration

Write-Host "Stopping all containers..." -ForegroundColor Yellow
docker compose down

Write-Host "`nStarting services (without local n8n)..." -ForegroundColor Yellow
docker compose up -d

Write-Host "`nWaiting for services to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host "`nChecking container status..." -ForegroundColor Yellow
docker compose ps

Write-Host "`nServices restarted. The local n8n has been removed." -ForegroundColor Green
Write-Host "Now using n8n cloud at: https://sahajk2089.app.n8n.cloud" -ForegroundColor Green
Write-Host "`nBackend API: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:3000/overview" -ForegroundColor Cyan
