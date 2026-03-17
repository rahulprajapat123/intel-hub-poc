@echo off
echo ========================================
echo Restarting Backend and Fetching SEC EDGAR Data
echo ========================================
echo.

echo [1/4] Restarting backend...
docker compose restart backend
echo Waiting 20 seconds for backend to start...
timeout /t 20 /nobreak > nul

echo.
echo [2/4] Fetching SEC EDGAR data for competitors...
docker compose exec backend python scripts/ingest_sec_edgar.py

echo.
echo [3/4] Checking database...
docker compose exec postgres psql -U intel -d intel_hub -c "SELECT source_name, COUNT(*) FROM raw_sources WHERE source_name='sec_edgar' GROUP BY source_name;"

echo.
echo [4/4] Viewing sample records...
docker compose exec postgres psql -U intel -d intel_hub -c "SELECT source_name, source_type, COUNT(*) FROM normalized_records WHERE source_name='sec_edgar' GROUP BY source_name, source_type;"

echo.
echo ========================================
echo Complete! View data at:
echo   http://localhost:8000/benchmark?source_name=sec_edgar
echo   http://localhost:3000/benchmark
echo ========================================
pause
