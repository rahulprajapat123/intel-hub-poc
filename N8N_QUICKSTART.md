# 🚀 n8n Workflow - Quick Start Card

## ✅ Status: Ready to Configure

### What's Working
- ✅ Backend is running on http://localhost:8000
- ✅ SEC EDGAR adapter is functional
- ✅ 2 workflow files are ready to import
- ✅ API endpoints tested and working

---

## 📥 Import Workflows (2 Options)

### Option 1: Manual Trigger Webhook (Recommended First)
**File**: `n8n/intel-hub-webhook-trigger.json`

**What it does**: 
- Provides a webhook URL to trigger data fetching on-demand
- You can call it from PowerShell, curl, or any HTTP client
- Returns immediate results

**Use case**: Testing, manual fetches, API integration

### Option 2: Scheduled Fetcher
**File**: `n8n/intel-hub-sec-edgar-workflow.json`

**What it does**:
- Runs automatically every day at 6 AM
- Fetches SEC filings from multiple competitors
- Stores everything in your database

**Use case**: Automated daily competitive intelligence

---

## 🔧 Setup Steps (5 Minutes)

### 1. Open n8n Cloud
```
https://sahajk2089.app.n8n.cloud
```

### 2. Import Workflow
1. Click "+ Add workflow"
2. Click menu (⋮) → "Import from File" 
3. Select: `n8n/intel-hub-webhook-trigger.json`
4. Click "Import"

### 3. Configure URL

**Current Issue**: n8n cloud can't reach `http://localhost:8000`

**Solution A - Use ngrok (Recommended)**:
```powershell
# Download ngrok from: https://ngrok.com/download
# Then run:
ngrok http 8000

# Copy the https URL (e.g., https://abc123.ngrok.io)
# Use this in your workflow
```

**Solution B - Deploy Backend**:
- Deploy to Heroku, Railway, Render, etc.
- Use the deployed URL

**Solution C - Test Locally Only**:
- Keep localhost URL
- Test manually in n8n (won't work with scheduled triggers)

### 4. Update Workflow Nodes

In n8n workflow, click each **HTTP Request** node:
- Find the "URL" field
- Replace `https://your-backend-url.com` with your actual URL
- Click "Save"

**Nodes to update**:
- "Fetch SEC Data" (in webhook workflow)
- All "Fetch" nodes (in scheduled workflow)

### 5. Test It!

1. Click "Test workflow" button
2. Click "Execute workflow"
3. Should see green checkmarks ✅
4. Check data at: http://localhost:8000/benchmark

---

## 🧪 Quick Test (Skip n8n Setup)

Want to test locally first? Run this:

```powershell
# Test SEC EDGAR directly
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

Write-Output "✅ Ingested: $($result.records_created) SEC filings"
Write-Output "View at: http://localhost:8000/benchmark?source_name=sec_edgar"
```

---

## 📋 Workflow Comparison

| Feature | Webhook Trigger | Scheduled Fetcher |
|---------|----------------|-------------------|
| **Trigger** | Manual/API call | Automatic (daily) |
| **Companies** | Any (your choice) | Intel, AMD, Nvidia, Qualcomm |
| **Filing Types** | Any (your choice) | 10-K, 8-K, 10-Q |
| **Customization** | High | Medium |
| **Best For** | Testing, Ad-hoc | Production, Automation |

---

## 🎯 Webhook Example

Once webhook workflow is active in n8n:

```powershell
# Get webhook URL from n8n (shown in Webhook node)
$url = "https://sahajk2089.app.n8n.cloud/webhook/intel-hub-trigger"

# Call it with custom parameters
$data = @{
    company = "nvidia"        # or intel, amd, qualcomm
    filing_type = "8-K"      # or 10-K, 10-Q, DEF 14A
    limit = 5                # number of filings
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri $url -Method POST -Body $data -ContentType "application/json"
$response | ConvertTo-Json
```

Expected response:
```json
{
  "status": "success",
  "message": "SEC EDGAR data fetched successfully",
  "company": "nvidia",
  "filing_type": "8-K",
  "records_created": 5
}
```

---

## 🔍 View Your Data

After running workflows:

**API**:
```powershell
# All SEC data
Invoke-RestMethod -Uri "http://localhost:8000/benchmark?source_name=sec_edgar"

# Specific company
Invoke-RestMethod -Uri "http://localhost:8000/benchmark?competitor=Intel"

# Recent filings
Invoke-RestMethod -Uri "http://localhost:8000/benchmark?source_name=sec_edgar&limit=10"
```

**Browser**:
- API Docs: http://localhost:8000/docs
- Benchmark: http://localhost:8000/benchmark
- Frontend: http://localhost:3000/benchmark

**Database**:
```powershell
docker compose exec postgres psql -U intel -d intel_hub -c "SELECT COUNT(*) FROM normalized_records WHERE source_name='sec_edgar';"
```

---

## ❓ FAQ

**Q: Do I need ngrok?**
A: Only if you want n8n cloud to reach your local backend. For testing manually in n8n, it's optional.

**Q: Can I test without n8n?**
A: Yes! Use PowerShell commands to call `/ingest/source` directly.

**Q: How do I schedule workflows?**
A: Import the scheduled workflow, activate it in n8n. Or add a Schedule Trigger node to any workflow.

**Q: What if n8n workflow fails?**
A: Click the red node in n8n execution view, check ERROR tab for details. Common: wrong URL, backend down, timeout.

**Q: Can I modify workflows?**
A: Absolutely! Clone them, add nodes, change logic. They're templates.

---

## 📖 Full Documentation

- **[N8N_READY.md](N8N_READY.md)** - Complete setup guide (this file)
- **[N8N_WORKFLOW_SETUP.md](N8N_WORKFLOW_SETUP.md)** - Detailed configuration
- **[N8N_CLOUD_SETUP.md](N8N_CLOUD_SETUP.md)** - Cloud connection info
- **[SEC_EDGAR_GUIDE.md](SEC_EDGAR_GUIDE.md)** - SEC EDGAR data details

---

## ✅ Checklist

Before activating workflows:

- [ ] Backend is running (`docker compose ps`)
- [ ] SEC EDGAR works (`test with PowerShell command above`)
- [ ] Workflow imported into n8n cloud
- [ ] Backend URL updated in all HTTP nodes
- [ ] Tested manually in n8n (green checkmarks)
- [ ] (Optional) ngrok running for public access

---

## 🆘 Need Help?

**Backend not working?**
```powershell
docker compose restart backend
docker compose logs backend --tail 30
```

**Can't import workflow?**
- Check file exists: `ls n8n/*.json`
- Try copy-paste JSON content into n8n directly

**Workflow fails execution?**
- Check backend URL is correct
- Test URL in browser: `http://your-url/docs`
- Check n8n execution error message

**No data appearing?**
- Check backend logs
- Test endpoint directly with PowerShell
- Verify SEC EDGAR adapter is loaded

---

**🎉 Ready to Start!**

1. Import `n8n/intel-hub-webhook-trigger.json` into n8n cloud
2. Update the URL in "Fetch SEC Data" node
3. Click "Test workflow" → "Execute workflow"
4. Check data at http://localhost:8000/benchmark

**Questions?** Check the full docs in N8N_WORKFLOW_SETUP.md
