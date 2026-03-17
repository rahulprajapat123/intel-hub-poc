# ✅ n8n Workflow Setup Complete

## What I've Built for You

### 🎯 2 Ready-to-Use n8n Workflows

#### 1. **Scheduled SEC EDGAR Fetcher**
**File**: [n8n/intel-hub-sec-edgar-workflow.json](n8n/intel-hub-sec-edgar-workflow.json)

- ⏰ Runs automatically every day at 6 AM
- 📊 Fetches Intel, AMD, Nvidia, Qualcomm SEC filings
- 💾 Stores data in your backend database
- 📝 Logs execution results

#### 2. **Manual Webhook Trigger**
**File**: [n8n/intel-hub-webhook-trigger.json](n8n/intel-hub-webhook-trigger.json)

- 🔗 Provides a webhook URL for on-demand triggers
- 🎛️ Flexible: specify any company, filing type, limit
- ⚡ Returns results immediately
- 🔄 Can be called from anywhere (API, scripts, other workflows)

---

## 🚀 Quick Start (3 Steps)

### Step 1: Import Workflows

1. Go to **https://sahajk2089.app.n8n.cloud**
2. Click "+ Add workflow"
3. Click menu (⋮) → "Import from File"
4. Import both JSON files from `n8n/` folder

### Step 2: Configure Backend URL

You have 2 options:

#### Option A: Use ngrok (Quick & Easy)

Run this script to expose your backend publicly:
```powershell
.\test_n8n_workflow.ps1
```

This will:
- Start ngrok tunnel
- Give you a public URL
- Test your backend
- Show you exactly what to configure

Copy the public URL and update all HTTP Request nodes in your workflows.

#### Option B: Use Localhost

If testing locally (n8n cloud won't reach it):
- Keep the URL as `http://localhost:8000`
- Run workflows manually in test mode
- Won't work with scheduled triggers

### Step 3: Test & Activate

1. Open workflow in n8n
2. Click "Test workflow"
3. Click "Execute workflow"
4. Watch it run successfully ✅
5. Toggle "Active" to enable scheduling

---

## 📋 Configuration Checklist

In each workflow, update these nodes:

- [ ] **Fetch Intel 10-K**: Change URL to your backend
- [ ] **Fetch AMD 8-K**: Change URL to your backend
- [ ] **Fetch Nvidia 10-Q**: Change URL to your backend
- [ ] **Fetch Qualcomm Filings**: Change URL to your backend
- [ ] **Log to Backend**: Change URL (optional)

**Find & Replace**: 
- Search for: `https://your-backend-url.com`
- Replace with: Your actual URL (from ngrok or deployed)

---

## 🧪 Test Your Workflow

### Test Scheduled Workflow

In n8n:
1. Open "Intel Hub - SEC EDGAR Data Fetcher"
2. Click "Test workflow"
3. Should see all nodes succeed with green checks

### Test Webhook Workflow

From PowerShell:
```powershell
# Get webhook URL from n8n (shown in Webhook node)
$webhookUrl = "https://sahajk2089.app.n8n.cloud/webhook/intel-hub-trigger"

# Call it
$body = @{
    company = "nvidia"
    filing_type = "10-Q"
    limit = 3
} | ConvertTo-Json

Invoke-RestMethod -Uri $webhookUrl -Method POST -Body $body -ContentType "application/json"
```

Expected response:
```json
{
  "status": "success",
  "message": "SEC EDGAR data fetched successfully",
  "company": "nvidia",
  "records_created": 3
}
```

---

## 🎨 Customize Workflows

### Change Schedule

Click "Schedule Trigger" node:
- Change to hourly, weekly, or monthly
- Set different times
- Add multiple schedules

### Add More Companies

Duplicate a "Fetch" node:
- Click node → Copy (Ctrl+C)
- Paste (Ctrl+V)
- Update company name and filing type
- Connect to Merge node

### Add Notifications

Add after "Log to Backend":
- Slack node
- Email node
- Discord/Telegram node
- Send success/failure alerts

### Chain Multiple Operations

Extend the workflow:
```
Fetch Data → Normalize → Classify → Generate Radar → Send Report
```

---

## 🔗 Available Backend Endpoints

Your workflows can call:

| Endpoint | Purpose | Example Payload |
|----------|---------|----------------|
| `/ingest/source` | Ingest SEC/other data | See workflow JSON |
| `/normalize` | Normalize records | `{"raw_source_id": "..."}` |
| `/classify` | Classify with LLM | `{"run_recent": true, "limit": 50}` |
| `/radar/run` | Generate change events | `{}` |
| `/benchmark` | Get competitive data | GET request |
| `/n8n/webhook/daily-monitoring` | Log execution | See workflow JSON |

---

## 📊 What Data You'll Get

Each execution fetches:

- **Intel**: 10-K annual reports (strategy, financials, risks)
- **AMD**: 8-K current events (acquisitions, executive changes)
- **Nvidia**: 10-Q quarterly reports (GPU/AI business updates)
- **Qualcomm**: All recent filings (mobile, IoT, partnerships)

All stored in your database with:
- Direct links to SEC documents
- Filing dates and types
- Competitor classification
- Automatic tagging

---

## 🐛 Troubleshooting

### "Could not connect to URL"

**Cause**: Backend URL incorrect or not reachable

**Fix**:
1. Check backend is running: `docker compose ps`
2.Use ngrok: `.\test_n8n_workflow.ps1`
3. Test URL in browser: Visit `/docs` endpoint
4. Update URL in workflow nodes

### "Execution failed"

**Cause**: Various issues

**Fix**:
1. Click the red node in n8n
2. Check "ERROR" tab at bottom
3. Read the error message
4. Common issues:
   - Wrong URL format
   - Backend not responding
   - Invalid JSON in payload
   - Timeouts (increase in node settings)

### ngrok "Session Expired"

**Cause**: Free ngrok sessions expire

**Fix**:
- Restart ngrok: `.\test_n8n_workflow.ps1`
- Get new URL
- Update workflows
- Or sign up for ngrok account (longer sessions)

### No Data in Backend

**Cause**: Workflow ran but data not saved

**Fix**:
1. Check backend logs: `docker compose logs backend --tail 50`
2. Test endpoint manually:
   ```powershell
   $body = @{source_name="sec_edgar";source_type="regulatory";payload=@{company="intel";limit=1}} | ConvertTo-Json -Depth 3
   Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
   ```
3. Check database: `http://localhost:8000/benchmark`

---

## 📚 Documentation

- **Full Setup Guide**: [N8N_WORKFLOW_SETUP.md](N8N_WORKFLOW_SETUP.md) 
- **n8n Cloud Setup**: [N8N_CLOUD_SETUP.md](N8N_CLOUD_SETUP.md)
- **Your n8n Cloud**: https://sahajk2089.app.n8n.cloud
- **Backend API Docs**: http://localhost:8000/docs
- **n8n Docs**: https://docs.n8n.io

---

## ✅ Verification Steps

Run these to verify everything works:

### 1. Check Backend
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/docs" -Method GET -UseBasicParsing
```
Should return HTML.

### 2. Test SEC EDGAR
```powershell
$body = @{source_name="sec_edgar";source_type="regulatory";payload=@{company="intel";filing_type="10-K";limit=1}} | ConvertTo-Json -Depth 3
$result = Invoke-RestMethod -Uri "http://localhost:8000/ingest/source" -Method POST -Body $body -ContentType "application/json"
Write-Output "Ingested: $($result.records_created) records"
```
Should show "Ingested: 1 records" or more.

### 3. View Data
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/benchmark?source_name=sec_edgar&limit=5"
```
Should return SEC filing records.

### 4. Test n8n (After Setup)
Use webhook URL from n8n or run scheduled workflow manually.

---

## 🎯 Summary

✅ **2 workflows created** - Ready to import
✅ **Test script provided** - `test_n8n_workflow.ps1`
✅ **Full documentation** - Setup guides and examples
✅ **Backend configured** - SEC EDGAR adapter working
✅ **All endpoints ready** - API tested and functional

**Next Action**: Run `.\test_n8n_workflow.ps1` to get your public URL and configure workflows!

---

## 🚀 Pro Tips

1. **Use Credentials** in n8n for API keys (more secure)
2. **Add Error Triggers** for failed workflows
3. **Enable Execution History** to debug issues
4. **Use Sticky Notes** in workflows for documentation
5. **Version Control** - Export workflows after changes
6. **Monitor Executions** in n8n dashboard regularly

---

**Ready to start!** Run the test script and import your workflows. 🎉
