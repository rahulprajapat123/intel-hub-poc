# Test SEC EDGAR Integration
# This script tests the SEC EDGAR adapter and fetches sample data

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "SEC EDGAR Integration Test" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check if backend is running
Write-Host "1. Checking backend status..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/docs" -Method GET -ErrorAction Stop
    Write-Host "   ✅ Backend is running" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Backend is not running. Please start with: docker compose up -d" -ForegroundColor Red
    exit 1
}

Write-Host "`n2. Restarting backend to load SEC EDGAR adapter..." -ForegroundColor Yellow
docker compose restart backend
Write-Host "   Waiting 15 seconds for backend to restart..." -ForegroundColor Gray
Start-Sleep -Seconds 15

# Test 1: Fetch Intel 10-K filings
Write-Host "`n3. Testing: Fetch Intel's recent 10-K (annual reports)..." -ForegroundColor Yellow
$intelPayload = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "intel"
        filing_type = "10-K"
        limit = 3
    }
} | ConvertTo-Json -Depth 3

try {
    $result = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $intelPayload -ContentType "application/json"
    Write-Host "   ✅ Intel 10-K: Ingested $($result.records_created) record(s)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: Fetch AMD 8-K filings
Write-Host "`n4. Testing: Fetch AMD's recent 8-K (current reports)..." -ForegroundColor Yellow
$amdPayload = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "amd"
        filing_type = "8-K"
        limit = 3
    }
} | ConvertTo-Json -Depth 3

try {
    $result = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $amdPayload -ContentType "application/json"
    Write-Host "   ✅ AMD 8-K: Ingested $($result.records_created) record(s)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 3: Fetch Nvidia 10-Q filings
Write-Host "`n5. Testing: Fetch Nvidia's recent 10-Q (quarterly reports)..." -ForegroundColor Yellow
$nvidiaPayload = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "nvidia"
        filing_type = "10-Q"
        limit = 2
    }
} | ConvertTo-Json -Depth 3

try {
    $result = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $nvidiaPayload -ContentType "application/json"
    Write-Host "   ✅ Nvidia 10-Q: Ingested $($result.records_created) record(s)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

# Check database
Write-Host "`n6. Checking database for SEC EDGAR records..." -ForegroundColor Yellow
try {
    $dbCheck = docker compose exec postgres psql -U intel -d intel_hub -t -c "SELECT COUNT(*) FROM raw_sources WHERE source_name='sec_edgar';"
    $count = $dbCheck.Trim()
    Write-Host "   ✅ Found $count SEC EDGAR record(s) in database" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Could not check database" -ForegroundColor Yellow
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Test Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`nNext Steps:" -ForegroundColor White
Write-Host "  1. Run full ingestion:" -ForegroundColor Gray
Write-Host "     docker compose exec backend python scripts/ingest_sec_edgar.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "  2. View data in API:" -ForegroundColor Gray
Write-Host "     http://localhost:8000/benchmark" -ForegroundColor Cyan
Write-Host ""
Write-Host "  3. Check frontend:" -ForegroundColor Gray
Write-Host "     http://localhost:3000/overview" -ForegroundColor Cyan
Write-Host ""
Write-Host "  4. See SEC EDGAR guide:" -ForegroundColor Gray
Write-Host "     SEC_EDGAR_GUIDE.md" -ForegroundColor Cyan
Write-Host ""
