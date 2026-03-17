# Quick SEC EDGAR Data Fetch
# Run this to fetch competitive intelligence data

$ErrorActionPreference = "Continue"

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Fetching SEC EDGAR Competitive Data" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Fetch Intel 10-K
Write-Host "[1/5] Fetching Intel 10-K (annual reports)..." -ForegroundColor Yellow
$intel = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "intel"
        filing_type = "10-K"
        limit = 3
    }
} | ConvertTo-Json -Depth 3

try {
    $r1 = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $intel -ContentType "application/json" -TimeoutSec 30
    Write-Host "   ✅ Intel: $($r1.records_created) records" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Error or backend not ready" -ForegroundColor Yellow
}

# Step 2: Fetch AMD 8-K
Write-Host "`n[2/5] Fetching AMD 8-K (current events)..." -ForegroundColor Yellow
$amd = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "amd"
        filing_type = "8-K"
        limit = 5
    }
} | ConvertTo-Json -Depth 3

try {
    $r2 = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $amd -ContentType "application/json" -TimeoutSec 30
    Write-Host "   ✅ AMD: $($r2.records_created) records" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Error or backend not ready" -ForegroundColor Yellow
}

# Step 3: Fetch Nvidia 10-Q
Write-Host "`n[3/5] Fetching Nvidia 10-Q (quarterly reports)..." -ForegroundColor Yellow
$nvidia = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "nvidia"
        filing_type = "10-Q"
        limit = 3
    }
} | ConvertTo-Json -Depth 3

try {
    $r3 = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $nvidia -ContentType "application/json" -TimeoutSec 30
    Write-Host "   ✅ Nvidia: $($r3.records_created) records" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Error or backend not ready" -ForegroundColor Yellow
}

# Step 4: Fetch Qualcomm 10-K
Write-Host "`n[4/5] Fetching Qualcomm 10-K..." -ForegroundColor Yellow
$qualcomm = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "qualcomm"
        filing_type = "10-K"
        limit = 2
    }
} | ConvertTo-Json -Depth 3

try {
    $r4 = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $qualcomm -ContentType "application/json" -TimeoutSec 30
    Write-Host "   ✅ Qualcomm: $($r4.records_created) records" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Error or backend not ready" -ForegroundColor Yellow
}

# Step 5: View summary
Write-Host "`n[5/5] Fetching data summary..." -ForegroundColor Yellow
try {
    $summary = Invoke-RestMethod -Uri "http://localhost:8000/benchmark?limit=5" -Method GET -TimeoutSec 15
    $total = $summary.items.Count
    Write-Host "   ✅ Total records in system: $total" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Could not fetch summary" -ForegroundColor Yellow
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Data Fetch Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`nView your data:" -ForegroundColor White
Write-Host "  API: http://localhost:8000/benchmark" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:3000/benchmark" -ForegroundColor Cyan
Write-Host "  SEC Only: http://localhost:8000/benchmark?source_name=sec_edgar" -ForegroundColor Cyan
Write-Host ""
