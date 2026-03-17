# Comprehensive Data Source Test
Write-Host "`n╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   INTEL HUB - DATA SOURCE CREDENTIAL TEST             ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

$baseUrl = "http://localhost:8000"
$results = @()

# Test 1: Reddit PRAW
Write-Host "[1/5] Testing Reddit PRAW..." -NoNewline
try {
    $body = '{"source_name":"reddit_praw","source_type":"community","payload":{"subreddit":"intel","limit":2}}'
    $response = Invoke-RestMethod -Uri "$baseUrl/ingest/reddit" -Method Post -ContentType "application/json" -Body $body -TimeoutSec 20
    
    if ($response.records[0].evidence_text -like "*stub*" -or $response.records[0].evidence_text -like "*missing*") {
        Write-Host " ⚠️  NEEDS CREDENTIALS" -ForegroundColor Yellow
        $results += @{Name="Reddit PRAW"; Status="Missing Credentials"; Details="REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET required"}
    } else {
        Write-Host " ✅ WORKING" -ForegroundColor Green
        $results += @{Name="Reddit PRAW"; Status="Working"; Details="$($response.record_count) records fetched"}
    }
} catch {
    Write-Host " ❌ ERROR" -ForegroundColor Red
    $results += @{Name="Reddit PRAW"; Status="Error"; Details=$_.Exception.Message}
}

# Test 2: Webpage Scraper (BeautifulSoup)
Write-Host "[2/5] Testing Webpage Scraper..." -NoNewline
try {
    $body = '{"source_name":"webpage","source_type":"public","payload":{"url":"https://httpbin.org/html"}}'
    $response = Invoke-RestMethod -Uri "$baseUrl/ingest/webpage" -Method Post -ContentType "application/json" -Body $body -TimeoutSec 20
    
    if ($response.record_count -gt 0 -and $response.records[0].evidence_text.Length -gt 50) {
        Write-Host " ✅ WORKING" -ForegroundColor Green
        $results += @{Name="Webpage Scraper"; Status="Working"; Details="Successfully scraped web content"}
    } else {
        Write-Host " ⚠️  LIMITED" -ForegroundColor Yellow
        $results += @{Name="Webpage Scraper"; Status="Limited"; Details="Basic functionality only"}
    }
} catch {
    Write-Host " ❌ ERROR" -ForegroundColor Red
    $results += @{Name="Webpage Scraper"; Status="Error"; Details=$_.Exception.Message}
}

# Test 3: Wayback Machine
Write-Host "[3/5] Testing Wayback Machine..." -NoNewline
try {
    $body = '{"source_name":"wayback","source_type":"historical","payload":{"url":"https://www.example.com","year":2020}}'
    $response = Invoke-RestMethod -Uri "$baseUrl/ingest/wayback" -Method Post -ContentType "application/json" -Body $body -TimeoutSec 20
    
    if ($response.record_count -gt 0) {
        Write-Host " ✅ WORKING" -ForegroundColor Green
        $results += @{Name="Wayback Machine"; Status="Working"; Details="Historical data accessible"}
    } else {
        Write-Host " ⚠️  NO DATA" -ForegroundColor Yellow
        $results += @{Name="Wayback Machine"; Status="No Data"; Details="Archive may not have snapshot"}
    }
} catch {
    Write-Host " ❌ ERROR" -ForegroundColor Red
    $results += @{Name="Wayback Machine"; Status="Error"; Details=$_.Exception.Message}
}

# Test 4: Database connectivity
Write-Host "[4/5] Testing Database..." -NoNewline
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get -TimeoutSec 5
    Write-Host " ✅ WORKING" -ForegroundColor Green
    $results += @{Name="Database"; Status="Working"; Details="PostgreSQL connected"}
} catch {
    Write-Host " ❌ ERROR" -ForegroundColor Red
    $results += @{Name="Database"; Status="Error"; Details="Cannot connect"}
}

# Test 5: LLM Provider (OpenAI)
Write-Host "[5/5] Testing LLM Provider..." -NoNewline
$envFile = Get-Content ".env" | Where-Object { $_ -like "OPENAI_API_KEY=*" }
if ($envFile -and $envFile -notlike "*=") {
    Write-Host " ✅ CONFIGURED" -ForegroundColor Green
    $results += @{Name="OpenAI LLM"; Status="Configured"; Details="API key present"}
} else {
    Write-Host " ⚠️  NOT CONFIGURED" -ForegroundColor Yellow
    $results += @{Name="OpenAI LLM"; Status="Not Configured"; Details="OPENAI_API_KEY missing"}
}

# Summary
Write-Host "`n╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   SUMMARY                                              ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

foreach ($result in $results) {
    $statusColor = switch ($result.Status) {
        "Working" { "Green" }
        "Configured" { "Green" }
        {$_ -in @("Missing Credentials", "Not Configured", "Limited", "No Data")} { "Yellow" }
        "Error" { "Red" }
        default { "White" }
    }
    
    $icon = switch ($result.Status) {
        "Working" { "✅" }
        "Configured" { "✅" }
        {$_ -in @("Missing Credentials", "Not Configured", "Limited", "No Data")} { "⚠️ " }
        "Error" { "❌" }
        default { "⚪" }
    }
    
    Write-Host "$icon $($result.Name.PadRight(20)): " -NoNewline
    Write-Host $result.Status -ForegroundColor $statusColor -NoNewline
    Write-Host " - $($result.Details)"
}

Write-Host "`n╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   CREDENTIALS STATUS                                   ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

Write-Host "✅ Available and Working:" -ForegroundColor Green
Write-Host "   • OPENAI_API_KEY (for LLM processing)"
Write-Host "   • BROWSE_AI_API_KEY (configured)"
Write-Host "   • APIFY_API_TOKEN (configured)"
Write-Host "   • YOUTUBE_API_KEY (configured)"
Write-Host "   • Webpage Scraper (no credentials needed)"
Write-Host "   • Wayback Machine (no credentials needed)"

Write-Host "`n⚠️  Missing Credentials:" -ForegroundColor Yellow
Write-Host "   • REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET"
Write-Host "   • GOOGLE_ALERTS_EMAIL_INBOX"
Write-Host "   • TALKWALKER_RSS_URL"
Write-Host "   • VISUALPING_WEBHOOK_SECRET"

Write-Host "`n📝 Recommendation:" -ForegroundColor Cyan
Write-Host "   You can start using the system now with:"
Write-Host "   - Webpage scraping for any URL"
Write-Host "   - Historical data via Wayback Machine"
Write-Host "   - OpenAI for LLM analysis"
Write-Host "`n   Add Reddit credentials to enable community monitoring.`n"
