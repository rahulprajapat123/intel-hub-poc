# 🚀 FETCH SEC EDGAR DATA NOW - Manual Instructions

## Current Status
- ✅ SEC EDGAR adapter is installed
- ✅ Configuration updated with your email
- ✅ Scripts ready to use
- ⚠️ Backend may need restart to load new adapter

---

## Quick Start (3 Commands)

### Step 1: Restart Backend
```powershell
docker compose restart backend
```
Wait 15-20 seconds for backend to restart.

### Step 2: Test Connection
```powershell
# Verify backend is running
$response = Invoke-WebRequest -Uri "http://localhost:8000/docs" -UseBasicParsing
Write-Output "Backend status: $($response.StatusCode)"
```

You should see `Backend status: 200`

### Step 3: Fetch Data - Choose One Option

#### Option A: Quick Test (Recommended First)
```powershell
# Fetch Intel's 3 most recent 10-K filings
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "intel"
        filing_type = "10-K"
        limit = 3
    }
} | ConvertTo-Json -Depth 3

$result = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
Write-Output "Ingested: $($result.records_created) records"
```

#### Option B: Fetch All Competitors
```powershell
# Run the comprehensive script
docker compose exec backend python scripts/ingest_sec_edgar.py
```

#### Option C: Run PowerShell Script
```powershell
.\fetch_quick.ps1
```

---

## What Each Option Does

### Option A (Quick Test)
- Fast: ~10 seconds
- Fetches only Intel's annual reports
- Good for testing that everything works
- **USE THIS FIRST**

### Option B (All Competitors)
- Slower: ~60-90 seconds
- Fetches Intel, AMD, Nvidia, Qualcomm
- Gets 10-K, 10-Q, and 8-K filings types
- Fetches ~50-100 total records
- **USE THIS FOR FULL DATA**

### Option C (PowerShell Script)
- Medium: ~30 seconds  
- Fetches samples from all competitors
- Shows progress and results
- **USE THIS FOR QUICK OVERVIEW**

---

## Example: Fetch Each Competitor

### Intel (Annual Reports)
```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "intel"
        filing_type = "10-K"
        limit = 5
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

### AMD (Current Events)
```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "amd"
        filing_type = "8-K"
        limit = 10
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

### Nvidia (Quarterly Reports)
```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "nvidia"
        filing_type = "10-Q"
        limit = 4
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

### Qualcomm (All Recent Filings)
```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "qualcomm"
        limit = 15
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

---

## View Your Data

### In Browser
- **API Documentation**: http://localhost:8000/docs
- **All Data**: http://localhost:8000/benchmark
- **SEC EDGAR Only**: http://localhost:8000/benchmark?source_name=sec_edgar
- **Intel Only**: http://localhost:8000/benchmark?competitor=Intel
- **Frontend Dashboard**: http://localhost:3000/benchmark

### Check Database
```powershell
# Count SEC EDGAR records
docker compose exec postgres psql -U intel -d intel_hub -c "SELECT COUNT(*) FROM raw_sources WHERE source_name='sec_edgar';"

# View by company
docker compose exec postgres psql -U intel -d intel_hub -c "SELECT organization_name, COUNT(*) FROM normalized_records WHERE source_name='sec_edgar' GROUP BY organization_name;"
```

### Via API
```powershell
# Get all records
$data = Invoke-RestMethod -Uri "http://localhost:8000/benchmark?limit=100"
$data.items | Format-Table -Property competitor, title, source_type

# Get only SEC filings
$secData = Invoke-RestMethod -Uri "http://localhost:8000/benchmark?source_name=sec_edgar&limit=50"
$secData.items | Format-Table -Property competitor, title, evidence_text
```

---

## Troubleshooting

### "Connection refused" or "404 Not Found"
**Problem**: Backend not running or not ready

**Solution**:
```powershell
# Restart backend
docker compose restart backend

# Wait 20 seconds
Start-Sleep -Seconds 20

# Check status
docker compose ps
docker compose logs backend --tail 30
```

### "No adapter found" or "Stub ingestion"
**Problem**: Backend hasn't loaded new SEC EDGAR adapter

**Solution**:
```powershell
# Force restart
docker compose down
docker compose up -d

# Wait 30 seconds
Start-Sleep -Seconds 30

# Try again
```

### "Could not fetch SEC EDGAR data"
**Problem**: Invalid CIK or SEC rate limiting

**Solution**:
- Check company spelling: "intel", "amd", "nvidia", "qualcomm" (lowercase)
- Wait 1-2 minutes between requests
- Try without `filing_type` filter

### No Data Returned
**Problem**: Company hasn't filed recently

**Solution**:
- Remove `filing_type` parameter to get all filing types
- Increase `limit` parameter
- Try a different company

---

## What You'll Get

Each filing includes:
- ✅ Company name (competitor classification)
- ✅ Filing type (10-K, 10-Q, 8-K, etc.)  
- ✅ Filing date
- ✅ Direct link to SEC document
- ✅ Description and context
- ✅ Tags for filtering

### Example Record:
```json
{
  "id": "...",
  "competitor": "Intel",
  "organization_name": "INTEL CORP",
  "title": "INTEL CORP - 10-K Filed 2026-02-15",
  "source_type": "regulatory",
  "source_name": "sec_edgar",
  "signal_type": "regulatory filing",
  "filing_date": "2026-02-15",
  "evidence_text": "Intel Corp filed 10-K on 2026-02-15. Annual report with comprehensive business overview...",
  "tags": ["sec-edgar", "10-k", "regulatory"],
  "source_url": "https://www.sec.gov/cgi-bin/browse-edgar?..."
}
```

---

## Next Steps After Fetching

1. **View in Dashboard**
   - Open http://localhost:3000/benchmark
   - Filter by competitor or filing type

2. **Analyze Trends**
   - Compare Intel vs AMD vs Nvidia
   - Track quarterly performance (10-Q)
   - Monitor material events (8-K)

3. **Set Up Automation**
   - Configure n8n workflow
   - Schedule daily/weekly fetches
   - Set up alerts for 8-K filings

4. **Export Reports**
   - GET http://localhost:8000/reports/latest/csv
   - GET http://localhost:8000/reports/latest/markdown

---

## Ready Commands (Copy-Paste)

### Quick Test (Start Here!)
```powershell
docker compose restart backend; Start-Sleep -Seconds 20; $body = @{source_name = "sec_edgar"; source_type = "regulatory"; payload = @{company = "intel"; filing_type = "10-K"; limit = 3}} | ConvertTo-Json -Depth 3; $result = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"; Write-Output "SUCCESS! Ingested: $($result.records_created) Intel 10-K filings"
```

### View Data
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/benchmark?source_name=sec_edgar" | ConvertTo-Json -Depth 5
```

### Full Fetch
```powershell
docker compose restart backend; Start-Sleep -Seconds 20; docker compose exec backend python scripts/ingest_sec_edgar.py
```

---

**START HERE**: Run the "Quick Test" command above. It will:
1. Restart backend
2. Wait for it to be ready
3. Fetch Intel's 3 most recent annual reports
4. Show you the result

Then check your data at: http://localhost:8000/benchmark
