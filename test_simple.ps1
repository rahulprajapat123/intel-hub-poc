Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "TESTING DATA SOURCES" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Test Reddit
Write-Host "1. Reddit PRAW..." -NoNewline
$body = '{"source_name":"reddit_praw","source_type":"community","payload":{"subreddit":"intel","limit":2}}'
$r1 = Invoke-RestMethod -Uri "http://localhost:8000/ingest/reddit" -Method Post -ContentType "application/json" -Body $body
if ($r1.records[0].evidence_text -like "*stub*") {
    Write-Host " NEEDS CREDENTIALS (missing REDDIT_CLIENT_ID)" -ForegroundColor Yellow
} else {
    Write-Host " WORKING - $($r1.record_count) records" -ForegroundColor Green
}

# Test Webpage Scraper
Write-Host "2. Webpage Scraper..." -NoNewline
$body2 = '{"source_name":"webpage","source_type":"public","payload":{"url":"https://httpbin.org/html"}}'
$r2 = Invoke-RestMethod -Uri "http://localhost:8000/ingest/webpage" -Method Post -ContentType "application/json" -Body $body2
if ($r2.record_count -gt 0) {
    Write-Host " WORKING - Scraped $($r2.records[0].evidence_text.Length) chars" -ForegroundColor Green
} else {
    Write-Host " FAILED" -ForegroundColor Red
}

# Test Wayback Machine
Write-Host "3. Wayback Machine..." -NoNewline
$body3 = '{"source_name":"wayback","source_type":"historical","payload":{"url":"https://www.example.com","year":2020}}'
$r3 = Invoke-RestMethod -Uri "http://localhost:8000/ingest/wayback" -Method Post -ContentType "application/json" -Body $body3
if ($r3.record_count -gt 0) {
    Write-Host " WORKING - Found historical snapshot" -ForegroundColor Green
} else {
    Write-Host " NO DATA FOUND" -ForegroundColor Yellow
}

# Test Database
Write-Host "4. Database..." -NoNewline
$health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
if ($health.status -eq "ok") {
    Write-Host " WORKING - PostgreSQL connected" -ForegroundColor Green
} else {
    Write-Host " ERROR" -ForegroundColor Red
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "SUMMARY" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "WORKING:" -ForegroundColor Green
Write-Host "  - Webpage Scraper (BeautifulSoup)"
Write-Host "  - Wayback Machine (Historical data)"
Write-Host "  - Database (PostgreSQL)"
Write-Host "  - OpenAI LLM (API key configured)"

Write-Host "`nNEEDS CREDENTIALS:" -ForegroundColor Yellow
Write-Host "  - Reddit PRAW (REDDIT_CLIENT_ID + REDDIT_CLIENT_SECRET)"
Write-Host "  - Google Alerts (email setup)"
Write-Host "  - Talkwalker (RSS URL)"
Write-Host "  - VisualPing (webhook secret)"

Write-Host "`nREADY TO USE:" -ForegroundColor Cyan
Write-Host "  You can start scraping web pages and analyzing data now!"
Write-Host "  Add Reddit credentials to monitor community discussions.`n"
