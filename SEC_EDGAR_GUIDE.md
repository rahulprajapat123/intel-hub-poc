# SEC EDGAR Integration Guide

## What is SEC EDGAR?

**EDGAR** (Electronic Data Gathering, Analysis, and Retrieval) is the SEC's system for company filings. All public companies must file reports including:

- **10-K**: Annual reports (comprehensive business overview, financials, risks)
- **10-Q**: Quarterly reports (financial updates)
- **8-K**: Current reports (material events, acquisitions, executive changes)
- **DEF 14A**: Proxy statements (executive compensation, governance)
- **S-1**: IPO registration statements

## Important: No Login Required! ❌

**You DO NOT need to login to SEC.gov to access EDGAR data.**

The SEC EDGAR API is **completely public and free**. The credentials you shared are not needed.

### What is `SEC_EDGAR_USER_AGENT`?

This is **NOT a credential**. It's just an identifier (like "Company Name your-email@domain.com") that the SEC requires you to include in API requests so they can contact you if there are issues with your usage.

**Updated in your `.env`:**
```bash
SEC_EDGAR_USER_AGENT=Intel-Hub-Research prajapatrahul786786@gmail.com
```

## How to Use SEC EDGAR Integration

### Option 1: Run the Script (Inside Docker)

```powershell
# Restart backend to load new adapter
docker compose restart backend

# Wait for backend to start
Start-Sleep -Seconds 10

# Run the ingestion script
docker compose exec backend python scripts/ingest_sec_edgar.py
```

This will fetch recent 10-K, 10-Q, and 8-K filings for Intel, AMD, Nvidia, and Qualcomm.

### Option 2: API Endpoint

**Fetch Intel's recent 10-K (annual reports):**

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

**Fetch AMD's recent 8-K (current reports/events):**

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

**Fetch Nvidia's all recent filings:**

```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "nvidia"
        limit = 20
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

### Option 3: Using CIK (Company Identifier) Directly

If you know a company's CIK number:

```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        cik = "0000050863"  # Intel's CIK
        filing_type = "10-Q"
        limit = 4
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

## Supported Companies

The adapter has built-in CIK mappings for these companies:

| Company | CIK | Usage |
|---------|-----|-------|
| Intel | 0000050863 | `company: "intel"` |
| AMD | 0000002488 | `company: "amd"` |
| Nvidia | 0001045810 | `company: "nvidia"` |
| Qualcomm | 0000804328 | `company: "qualcomm"` |
| Broadcom | 0001730168 | `company: "broadcom"` |
| Micron | 0000723125 | `company: "micron"` |
| Texas Instruments | 0000097476 | `company: "texas_instruments"` |
| TSMC | 0001046179 | `company: "tsmc"` |

## Payload Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `company` | string | No | Company name (intel, amd, nvidia, etc.) |
| `cik` | string | No | SEC CIK number (10 digits, zero-padded) |
| `filing_type` | string | No | Filing type to filter (10-K, 10-Q, 8-K, etc.) |
| `limit` | integer | No | Number of recent filings to fetch (default: 10) |

**Note**: Either `company` or `cik` must be provided.

## What Data is Retrieved?

For each filing, the adapter extracts:

- **Company name** and **competitor classification**
- **Filing type** (10-K, 10-Q, 8-K, etc.)
- **Filing date**
- **Direct link** to the filing document
- **Description** and context about the filing type
- **Accession number** for tracking

## Common Filing Types

### 10-K (Annual Report)
- Filed once per year
- Comprehensive business overview
- Full financial statements
- Risk factors
- Management discussion & analysis
- **Use case**: Annual competitive analysis, strategic changes

### 10-Q (Quarterly Report)
- Filed 3 times per year (Q1, Q2, Q3)
- Interim financial statements
- Updates on business operations
- **Use case**: Track quarterly performance trends

### 8-K (Current Report)
- Filed as events occur
- Material events: acquisitions, executive changes, financial results
- Product launches, contract wins/losses
- **Use case**: Real-time competitive intelligence alerts

### DEF 14A (Proxy Statement)
- Annual shareholder meeting materials
- Executive compensation details
- Board composition
- **Use case**: Leadership and governance tracking

## Example: Complete Workflow

### 1. Restart Backend and Ingest Data

```powershell
# Restart to load SEC EDGAR adapter
docker compose restart backend
Start-Sleep -Seconds 10

# Ingest SEC filings
docker compose exec backend python scripts/ingest_sec_edgar.py
```

### 2. Check Ingested Data

```powershell
# Check database
docker compose exec postgres psql -U intel -d intel_hub -c "SELECT source_name, COUNT(*) FROM normalized_records WHERE source_name='sec_edgar' GROUP BY source_name;"
```

### 3. View via API

```powershell
# Get all SEC EDGAR records
Invoke-RestMethod -Uri "http://localhost:8000/benchmark?source_name=sec_edgar" -Method GET
```

## Rate Limits

The SEC enforces rate limits:
- **10 requests per second** per IP address
- The adapter includes built-in delays to comply
- If you get HTTP 429 errors, reduce request frequency

## Finding CIK Numbers

### Method 1: SEC Website
1. Go to https://www.sec.gov/edgar/searchedgar/companysearch
2. Search for company name
3. CIK appears in the URL

### Method 2: Company Tickers JSON
```powershell
# Download full ticker-to-CIK mapping
Invoke-RestMethod -Uri "https://www.sec.gov/files/company_tickers.json"
```

## Troubleshooting

### "Could not fetch SEC EDGAR data"
- Check internet connectivity
- Verify CIK is correct (10 digits, zero-padded)
- Check SEC website status: https://www.sec.gov/

### "No recent filings found"
- Try removing `filing_type` filter
- Increase `limit` parameter
- Verify the company files with SEC (some private companies don't)

### Rate Limit Errors
- Wait 1-2 minutes between bulk requests
- Reduce `limit` parameter
- Contact SEC if you need higher limits

## API Reference

### SEC EDGAR Endpoints Used

1. **Company Submissions**
   ```
   GET https://data.sec.gov/submissions/CIK{cik}.json
   ```

2. **Company Facts** (XBRL financial data)
   ```
   GET https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json
   ```

3. **Filing Document**
   ```
   GET https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{document}
   ```

## Next Steps

1. ✅ SEC EDGAR adapter is installed and configured
2. ✅ Your User-Agent is set in `.env`
3. Run the ingestion script to fetch competitive intelligence
4. Set up n8n workflow to auto-fetch filings daily/weekly
5. Use the data for competitive benchmarking

## Resources

- **SEC EDGAR**: https://www.sec.gov/edgar
- **SEC API Documentation**: https://www.sec.gov/edgar/sec-api-documentation
- **Company Search**: https://www.sec.gov/edgar/searchedgar/companysearch
- **Filing Types Guide**: https://www.sec.gov/forms

---

**Remember**: No login required! The SEC EDGAR API is completely public and free to use with proper User-Agent header.
