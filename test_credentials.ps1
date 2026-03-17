Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  TESTING DATA SOURCE CREDENTIALS" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

$baseUrl = "http://localhost:8000"

# Test 1: Reddit (no credentials)
Write-Host "1. Reddit PRAW..." -NoNewline
try {
    $body = @{
        source_name = "reddit_praw"
        source_type = "community"
        payload = @{
            subreddit = "intel"
            limit = 3
        }
    } | ConvertTo-Json
    
    $result = Invoke-RestMethod -Uri "$baseUrl/ingest/reddit" -Method Post -Headers @{"Content-Type"="application/json"} -Body $body -TimeoutSec 30
    if ($result.status -eq "success") {
        Write-Host " ✅ SUCCESS - $($result.ingested_count) records" -ForegroundColor Green
    } else {
        Write-Host " ⚠️  $($result.status)" -ForegroundColor Yellow
    }
} catch {
    Write-Host " ❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: Generic Webpage Scraper
Write-Host "2. Webpage Scraper (BeautifulSoup)..." -NoNewline
try {
    $body = @{
        source_name = "webpage"
        source_type = "public"
        payload = @{
            url = "https://www.intel.com/content/www/us/en/partner-with-intel/overview.html"
        }
    } | ConvertTo-Json
    
    $result = Invoke-RestMethod -Uri "$baseUrl/ingest/webpage" -Method Post -Headers @{"Content-Type"="application/json"} -Body $body -TimeoutSec 30
    if ($result.status -eq "success") {
        Write-Host " ✅ SUCCESS - $($result.ingested_count) records" -ForegroundColor Green
    } else {
        Write-Host " ⚠️  $($result.status)" -ForegroundColor Yellow
    }
} catch {
    Write-Host " ❌ FAILED" -ForegroundColor Red
}

# Test 3: Wayback Machine
Write-Host "3. Wayback Machine..." -NoNewline
try {
    $body = @{
        source_name = "wayback"
        source_type = "historical"
        payload = @{
            url = "https://www.intel.com/content/www/us/en/partner-with-intel/overview.html"
            year = 2023
        }
    } | ConvertTo-Json
    
    $result = Invoke-RestMethod -Uri "$baseUrl/ingest/wayback" -Method Post -Headers @{"Content-Type"="application/json"} -Body $body -TimeoutSec 30
    if ($result.status -eq "success") {
        Write-Host " ✅ SUCCESS - $($result.ingested_count) records" -ForegroundColor Green
    } else {
        Write-Host " ⚠️  $($result.status)" -ForegroundColor Yellow
    }
} catch {
    Write-Host " ❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  SUMMARY" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ = Working and fetching data"
Write-Host "⚠️  = Configured but needs credentials/setup"
Write-Host "❌ = Failed or not configured`n"

Write-Host "Missing Credentials:" -ForegroundColor Yellow
Write-Host "  - REDDIT_CLIENT_ID & REDDIT_CLIENT_SECRET (for Reddit PRAW)"
Write-Host "  - GOOGLE_ALERTS_EMAIL_INBOX (for Google Alerts)"
Write-Host "  - TALKWALKER_RSS_URL (for Talkwalker)"
Write-Host "  - VISUALPING_WEBHOOK_SECRET (for VisualPing)`n"

Write-Host "Available Credentials:" -ForegroundColor Green
Write-Host "  ✓ OPENAI_API_KEY"
Write-Host "  ✓ BROWSE_AI_API_KEY"
Write-Host "  ✓ APIFY_API_TOKEN"
Write-Host "  ✓ YOUTUBE_API_KEY`n"
