docker compose restart backend
timeout /t 20 /nobreak
echo Testing backend...
curl -s http://localhost:8000/docs > nul && echo Backend is ready! || echo Backend may not be ready

echo.
echo Fetching Intel 10-K data...
curl -X POST http://localhost:8000/ingest/source -H "Content-Type: application/json" -d "{\"source_name\":\"sec_edgar\",\"source_type\":\"regulatory\",\"payload\":{\"company\":\"intel\",\"filing_type\":\"10-K\",\"limit\":3}}"

echo.
echo.
echo View your data at:
echo http://localhost:8000/benchmark?source_name=sec_edgar
echo.
pause
