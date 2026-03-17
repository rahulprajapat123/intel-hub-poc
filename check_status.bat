@echo off
echo ====================================
echo Checking Intel Hub Services Status
echo ====================================
echo.

echo Checking Docker containers...
docker ps --filter "name=intel_hub" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
echo.

echo ====================================
echo Testing Backend API...
curl -s http://localhost:8000/docs > nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Backend API is responding on http://localhost:8000
) else (
    echo [WARN] Backend API may not be running
)
echo.

echo Testing Frontend...
curl -s http://localhost:3000 > nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Frontend is responding on http://localhost:3000
) else (
    echo [WARN] Frontend may not be running
)
echo.

echo ====================================
echo To restart services:
echo   docker compose down
echo   docker compose up -d
echo.
echo To test n8n cloud connection:
echo   Visit: http://localhost:8000/docs
echo   Test endpoint: GET /n8n/test-connection
echo ====================================
pause
