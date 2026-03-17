# Quick Status Check and Restart Script

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Intel Hub - Service Manager" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Function to check if a port is listening
function Test-Port {
    param($Port, $ServiceName)
    try {
        $connection = Test-NetConnection -ComputerName localhost -Port $Port -InformationLevel Quiet -WarningAction SilentlyContinue
        if ($connection) {
            Write-Host "[OK] $ServiceName is running on port $Port" -ForegroundColor Green
            return $true
        } else {
            Write-Host "[WARN] $ServiceName is not responding on port $Port" -ForegroundColor Yellow
            return $false
        }
    } catch {
        Write-Host "[WARN] Could not check $ServiceName on port $Port" -ForegroundColor Yellow
        return $false
    }
}

Write-Host "Checking services...`n" -ForegroundColor Yellow

# Check ports
$backendOk = Test-Port -Port 8000 -ServiceName "Backend API"
$frontendOk = Test-Port -Port 3000 -ServiceName "Frontend"
$dbOk = Test-Port -Port 5432 -ServiceName "PostgreSQL"

Write-Host "`n========================================" -ForegroundColor Cyan

# Ask user if they want to restart
if (!$backendOk -or !$frontendOk -or !$dbOk) {
    Write-Host "`nSome services are not running." -ForegroundColor Yellow
    $restart = Read-Host "Do you want to restart services? (y/n)"
    
    if ($restart -eq 'y' -or $restart -eq 'Y') {
        Write-Host "`nStopping containers..." -ForegroundColor Yellow
        docker compose down
        
        Write-Host "Starting containers..." -ForegroundColor Yellow
        docker compose up -d
        
        Write-Host "Waiting 15 seconds for services to start..." -ForegroundColor Yellow
        Start-Sleep -Seconds 15
        
        Write-Host "`nRechecking services..." -ForegroundColor Cyan
        Test-Port -Port 8000 -ServiceName "Backend API" | Out-Null
        Test-Port -Port 3000 -ServiceName "Frontend" | Out-Null
        Test-Port -Port 5432 -ServiceName "PostgreSQL" | Out-Null
    }
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Service URLs:" -ForegroundColor White
Write-Host "  Backend API:  http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  Frontend:     http://localhost:3000/overview" -ForegroundColor Cyan
Write-Host "  n8n Cloud:    https://sahajk2089.app.n8n.cloud" -ForegroundColor Cyan
Write-Host "`n  Test n8n:     http://localhost:8000/n8n/test-connection" -ForegroundColor Magenta
Write-Host "========================================`n" -ForegroundColor Cyan
