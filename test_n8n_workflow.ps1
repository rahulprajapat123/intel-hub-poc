# Quick n8n Workflow Testing

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "n8n Workflow Testing" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Check if ngrok is available
Write-Host "[1/5] Checking for ngrok..." -ForegroundColor Yellow
$ngrokPath = Get-Command ngrok -ErrorAction SilentlyContinue

if (-not $ngrokPath) {
    Write-Host "   ⚠️  ngrok not found" -ForegroundColor Yellow
    Write-Host "   Download from: https://ngrok.com/download" -ForegroundColor Gray
    Write-Host "   Or test with localhost (n8n cloud won't be able to reach it)" -ForegroundColor Gray
    $useNgrok = $false
} else {
    Write-Host "   ✅ ngrok found" -ForegroundColor Green
    $useNgrok = $true
}

# Step 2: Check backend
Write-Host "`n[2/5] Checking backend..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/docs" -Method GET -UseBasicParsing -TimeoutSec 5
    Write-Host "   ✅ Backend is running" -ForegroundColor Green
    $backendUrl = "http://localhost:8000"
} catch {
    Write-Host "   ❌ Backend not accessible" -ForegroundColor Red
    Write-Host "   Start with: docker compose up -d" -ForegroundColor Gray
    exit 1
}

# Step 3: Start ngrok if available
if ($useNgrok) {
    Write-Host "`n[3/5] Starting ngrok tunnel..." -ForegroundColor Yellow
    Write-Host "   This will expose your backend publicly" -ForegroundColor Gray
    
    # Start ngrok in background
    $ngrokProcess = Start-Process ngrok -ArgumentList "http 8000" -PassThru -WindowStyle Minimized
    Write-Host "   Waiting for ngrok to start..." -ForegroundColor Gray
    Start-Sleep -Seconds 5
    
    # Get ngrok URL
    try {
        $ngrokApi = Invoke-RestMethod -Uri "http://localhost:4040/api/tunnels" -Method GET
        $publicUrl = $ngrokApi.tunnels[0].public_url
        Write-Host "   ✅ ngrok tunnel active" -ForegroundColor Green
        Write-Host "   Public URL: $publicUrl" -ForegroundColor Cyan
        $backendUrl = $publicUrl
    } catch {
        Write-Host "   ⚠️  Could not get ngrok URL" -ForegroundColor Yellow
        $backendUrl = "http://localhost:8000"
    }
} else {
    Write-Host "`n[3/5] Skipping ngrok (not installed)" -ForegroundColor Yellow
    Write-Host "   Using localhost URL" -ForegroundColor Gray
}

# Step 4: Test backend endpoint
Write-Host "`n[4/5] Testing SEC EDGAR endpoint..." -ForegroundColor Yellow
$testPayload = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "intel"
        filing_type = "10-K"
        limit = 1
    }
} | ConvertTo-Json -Depth 3

try {
    $result = Invoke-RestMethod -Uri "$backendUrl/ingest/source" -Method POST -Body $testPayload -ContentType "application/json" -TimeoutSec 30
    Write-Host "   ✅ Endpoint working! Ingested: $($result.records_created) record(s)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Endpoint test failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Step 5: Show instructions
Write-Host "`n[5/5] n8n Workflow Configuration" -ForegroundColor Yellow
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`n1. Open n8n Cloud:" -ForegroundColor Yellow
Write-Host "   https://sahajk2089.app.n8n.cloud`n" -ForegroundColor Cyan

Write-Host "2. Import workflow file:" -ForegroundColor Yellow
Write-Host "   File: n8n/intel-hub-webhook-trigger.json" -ForegroundColor Gray
Write-Host "   Or: n8n/intel-hub-sec-edgar-workflow.json`n" -ForegroundColor Gray

Write-Host "3. Update HTTP Request nodes with this URL:" -ForegroundColor Yellow
Write-Host "   $backendUrl/ingest/source" -ForegroundColor Cyan
Write-Host "   (Replace 'https://your-backend-url.com' with URL above)`n" -ForegroundColor Gray

Write-Host "4. Test the workflow in n8n:" -ForegroundColor Yellow
Write-Host "   Click 'Test workflow' → 'Execute workflow'`n" -ForegroundColor Gray

if ($useNgrok) {
    Write-Host "⚠️  IMPORTANT: ngrok tunnel is running in background" -ForegroundColor Yellow
    Write-Host "   It will stay active until you close this window or stop it" -ForegroundColor Gray
    Write-Host "   To stop: Close the ngrok window or run: Stop-Process -Id $($ngrokProcess.Id)" -ForegroundColor Gray
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Configuration Details:" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Backend URL: $backendUrl" -ForegroundColor Cyan
Write-Host "API Docs: $backendUrl/docs" -ForegroundColor Cyan
Write-Host "n8n Cloud: https://sahajk2089.app.n8n.cloud" -ForegroundColor Cyan
Write-Host "Workflows: ./n8n/*.json" -ForegroundColor Cyan
Write-Host "Setup Guide: N8N_WORKFLOW_SETUP.md" -ForegroundColor Cyan
Write-Host ""

if ($useNgrok) {
    Write-Host "Press any key to stop ngrok and exit..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    Stop-Process -Id $ngrokProcess.Id -Force
    Write-Host "ngrok stopped." -ForegroundColor Green
}
