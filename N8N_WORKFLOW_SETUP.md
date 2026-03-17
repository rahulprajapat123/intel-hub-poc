# n8n Cloud Workflow Setup Guide

## Overview
This guide shows you how to set up working n8n workflows to automate SEC EDGAR data collection and other competitive intelligence tasks for your Intel Hub project.

---

## Step 1: Import Workflows into n8n Cloud

### Access Your n8n Cloud
1. Go to: https://sahajk2089.app.n8n.cloud
2. Login with your credentials
3. Click on "Workflows" in the left sidebar

### Import Workflow Files

We've created 2 ready-to-use workflows:

#### Workflow 1: SEC EDGAR Scheduled Fetcher
**File**: `n8n/intel-hub-sec-edgar-workflow.json`

**What it does**:
- Runs daily at 6 AM automatically
- Fetches SEC filings for Intel, AMD, Nvidia, Qualcomm
- Stores data in your backend
- Logs results

**To import**:
1. Click "+ Add workflow" in n8n
2. Click the menu (⋮) → "Import from File"
3. Select `intel-hub-sec-edgar-workflow.json`
4. Click "Import"

#### Workflow 2: Manual Trigger Webhook
**File**: `n8n/intel-hub-webhook-trigger.json`

**What it does**:
- Provides a webhook URL you can call from anywhere
- Fetches SEC data on-demand for any company
- Returns results immediately

**To import**:
1. Click "+ Add workflow"
2. Click the menu (⋮) → "Import from File"
3. Select `intel-hub-webhook-trigger.json`
4. Click "Import"

---

## Step 2: Configure Backend URL

After importing, you need to update the backend URL in each workflow:

### Option A: Use ngrok for Public Access (Recommended)

If your backend is running locally, expose it publicly:

```powershell
# Install ngrok if you haven't
# Download from: https://ngrok.com/download

# Expose your backend
ngrok http 8000
```

This will give you a public URL like: `https://abc123.ngrok.io`

### Option B: Deploy Backend Publicly

Or deploy your backend to a cloud service:
- Heroku
- Railway
- Render
- AWS/Azure/GCP

### Update Workflows

In n8n, for each HTTP Request node:
1. Click on the node
2. Find the "URL" field
3. Replace `https://your-backend-url.com` with your actual URL
   - ngrok: `https://abc123.ngrok.io`
   - deployed: `https://your-app.herokuapp.com`
4. Click "Save"

**Nodes to update**:
- Fetch Intel 10-K
- Fetch AMD 8-K
- Fetch Nvidia 10-Q
- Fetch Qualcomm Filings
- Log to Backend (optional)

---

## Step 3: Test the Workflows

### Test Scheduled Workflow

1. Open "Intel Hub - SEC EDGAR Data Fetcher" workflow
2. Click "Test workflow" button
3. Click "Execute workflow" (orange button)
4. Watch it run!

You should see:
- ✅ Set Context (green check)
- ✅ Fetch Intel 10-K (with data)
- ✅ Fetch AMD 8-K (with data)
- ✅ Fetch Nvidia 10-Q (with data)
- ✅ Fetch Qualcomm Filings (with data)
- ✅ Log to Backend

### Test Webhook Workflow

1. Open "Intel Hub - Manual Trigger Webhook" workflow
2. Click "Test workflow"
3. Copy the webhook URL shown (e.g., `https://sahajk2089.app.n8n.cloud/webhook/intel-hub-trigger`)
4. Open PowerShell and run:

```powershell
$body = @{
    company = "intel"
    filing_type = "10-K"
    limit = 3
} | ConvertTo-Json

Invoke-RestMethod -Uri "YOUR_WEBHOOK_URL" -Method POST -Body $body -ContentType "application/json"
```

You should get a response like:
```json
{
  "status": "success",
  "message": "SEC EDGAR data fetched successfully",
  "company": "intel",
  "filing_type": "10-K",
  "records_created": 3
}
```

---

## Step 4: Activate Scheduled Workflow

Once testing works:

1. Open "Intel Hub - SEC EDGAR Data Fetcher"
2. Click the toggle switch in the top right to set it to "Active"
3. The workflow will now run automatically every day at 6 AM

---

## Advanced Configuration

### Change Schedule

To run at different times:

1. Click on "Schedule Trigger" node
2. Modify "Interval" settings:
   - Daily, Weekly, Monthly, etc.
   - Choose hour and minute

### Fetch Different Companies

To add more companies or change filing types:

1. Click on any "Fetch" node
2. Edit the JSON body
3. Change `company`, `filing_type`, or `limit`

Example companies you can use:
- `intel`, `amd`, `nvidia`, `qualcomm`
- `broadcom`, `micron`, `texas_instruments`, `tsmc`

Example filing types:
- `10-K` - Annual reports
- `10-Q` - Quarterly reports
- `8-K` - Current events/material changes
- `DEF 14A` - Proxy statements
- Leave blank for all filing types

### Add Error Notifications

To get notified if workflows fail:

1. Add an "On Error" trigger path
2. Add a notification node:
   - Slack
   - Email
   - Discord
   - Telegram
3. Connect it to the error path

---

## Integration with Backend

### Available Backend Endpoints

Your workflows can call these endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/ingest/source` | POST | Ingest SEC EDGAR or other data |
| `/normalize` | POST | Normalize raw data |
| `/classify` | POST | Classify records with LLM |
| `/radar/run` | POST | Generate change radar events |
| `/benchmark` | GET | Get competitive benchmark data |
| `/n8n/webhook/daily-monitoring` | POST | Log workflow execution |

### Example: Complete Workflow

Here's a more complete workflow pattern:

```
1. Fetch SEC Data → /ingest/source
2. Normalize Data → /normalize (for each record)
3. Classify with LLM → /classify
4. Generate Radar → /radar/run
5. Get Report → /reports/latest/csv
6. Send Email with Report
```

---

## Webhook URLs for Your Backend

If you want your backend to trigger n8n workflows:

### Get Webhook URL from n8n

1. Create a workflow with a "Webhook" trigger
2. Copy the webhook URL
3. Call it from your backend

### Call from Backend

Add to your backend code:

```python
import requests

def trigger_n8n_workflow(data):
    webhook_url = "https://sahajk2089.app.n8n.cloud/webhook/intel-hub-trigger"
    response = requests.post(webhook_url, json=data)
    return response.json()
```

---

## Troubleshooting

### "Could not connect to URL"

**Problem**: Backend URL is incorrect or not accessible

**Solutions**:
1. Check backend is running: `docker compose ps`
2. If using ngrok, make sure it's running
3. Test URL in browser: `https://your-url.com/docs`
4. Check firewall settings

### "401 Unauthorized" or "403 Forbidden"

**Problem**: Authentication required

**Solution**:
- Add authentication to HTTP Request nodes if your backend requires it
- Or disable authentication for n8n webhook endpoints

### Workflow Fails Silently

**Problem**: Errors not visible

**Solution**:
1. Click on the failed node
2. Check "Error" tab at the bottom
3. Read error message
4. Add error handling in workflow

### No Data Returned

**Problem**: Backend not returning expected data

**Solution**:
1. Test backend endpoint directly:
   ```powershell
   Invoke-RestMethod -Uri "https://your-url.com/ingest/source" -Method POST -Body '{"source_name":"sec_edgar","source_type":"regulatory","payload":{"company":"intel","limit":3}}' -ContentType "application/json"
   ```
2. Check backend logs: `docker compose logs backend`
3. Verify SEC EDGAR adapter is working

---

## Quick Reference: Example Payloads

### Fetch Intel Annual Reports
```json
{
  "source_name": "sec_edgar",
  "source_type": "regulatory",
  "payload": {
    "company": "intel",
    "filing_type": "10-K",
    "limit": 5
  }
}
```

### Fetch AMD Material Events
```json
{
  "source_name": "sec_edgar",
  "source_type": "regulatory",
  "payload": {
    "company": "amd",
    "filing_type": "8-K",
    "limit": 20
  }
}
```

### Fetch All Nvidia Filings
```json
{
  "source_name": "sec_edgar",
  "source_type": "regulatory",
  "payload": {
    "company": "nvidia",
    "limit": 50
  }
}
```

---

## Resources

- **n8n Documentation**: https://docs.n8n.io
- **Your n8n Cloud**: https://sahajk2089.app.n8n.cloud
- **Backend API Docs**: http://localhost:8000/docs (or your deployed URL)
- **n8n Community**: https://community.n8n.io

---

## Next Steps

1. ✅ Import both workflow files into n8n cloud
2. ✅ Update backend URLs in all HTTP Request nodes
3. ✅ Test each workflow
4. ✅ Activate the scheduled workflow
5. ✅ Monitor executions in n8n cloud dashboard
6. ✅ Customize workflows for your specific needs

**Need help?** Check the n8n execution history to see what happened in each run.
