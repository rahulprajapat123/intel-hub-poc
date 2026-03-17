# Script to ingest all Apify datasets from data/manual/ into the backend
# Run this from the project root directory

$ErrorActionPreference = "Continue"

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "APIFY DATASET INGESTION" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Find all dataset files
$datasetFiles = Get-ChildItem -Path "data\manual\dataset_*.json" -File

if ($datasetFiles.Count -eq 0) {
    Write-Host "❌ No dataset files found in data/manual/" -ForegroundColor Red
    Write-Host "   Looking for files matching: dataset_*.json" -ForegroundColor Yellow
    exit 1
}

Write-Host "Found $($datasetFiles.Count) dataset files:`n" -ForegroundColor Green
foreach ($file in $datasetFiles) {
    Write-Host "  - $($file.Name)" -ForegroundColor White
}

# Track results
$results = @()
$apiBase = "http://localhost:8000"

# Function to determine source info from filename
function Get-SourceInfo {
    param($filename)
    
    $filename = $filename.ToLower()
    
    if ($filename -match 'reddit') {
        return @{
            source_name = 'reddit_apify'
            source_type = 'community'
            endpoint = '/ingest/source'
        }
    }
    elseif ($filename -match 'linkedin') {
        return @{
            source_name = 'linkedin_apify'
            source_type = 'industry'
            endpoint = '/ingest/source'
        }
    }
    elseif ($filename -match 'youtube') {
        return @{
            source_name = 'youtube_apify'
            source_type = 'media'
            endpoint = '/ingest/source'
        }
    }
    elseif ($filename -match 'twitter') {
        return @{
            source_name = 'twitter_apify'
            source_type = 'community'
            endpoint = '/ingest/source'
        }
    }
    elseif ($filename -match 'google-search') {
        return @{
            source_name = 'google_search_apify'
            source_type = 'search'
            endpoint = '/ingest/source'
        }
    }
    elseif ($filename -match 'website-change|monitor') {
        return @{
            source_name = 'website_monitor_apify'
            source_type = 'scrape'
            endpoint = '/ingest/source'
        }
    }
    else {
        return @{
            source_name = 'apify_manual'
            source_type = 'api'
            endpoint = '/ingest/apify'
        }
    }
}

# Function to transform Reddit items
function Transform-RedditItem {
    param($item)
    
    $text = "$($item.title)`n`n$($item.body)".Trim()
    
    return @{
        title = $item.title
        text = $text
        url = if ($item.url) { $item.url } else { $item.canonical_url }
        author = $item.author
        subreddit = $item.subreddit
        created_at = $item.created_utc
        score = $item.score
        comments = $item.num_comments
    }
}

# Function to transform LinkedIn items
function Transform-LinkedInItem {
    param($item)
    
    return @{
        title = "LinkedIn post by $($item.author.name)"
        text = $item.content
        url = $item.linkedinUrl
        author = $item.author.name
        company = $item.author.universalName
        post_type = $item.type
    }
}

# Function to transform YouTube items
function Transform-YouTubeItem {
    param($item)
    
    if (-not $item.title) {
        return $null  # Skip items without title (like channel URLs)
    }
    
    return @{
        title = $item.title
        text = if ($item.description) { $item.description } else { $item.title }
        url = $item.url
        channel = $item.channelName
        views = $item.viewCount
        date = $item.date
    }
}

# Function to transform Twitter items
function Transform-TwitterItem {
    param($item)
    
    return @{
        title = "Tweet by @$($item.username)"
        text = $item.text
        url = $item.url
        author = $item.username
        created_at = $item.created_at
        retweets = $item.retweet_count
        likes = $item.favorite_count
    }
}

# Function to transform Google Search items
function Transform-GoogleSearchItem {
    param($item)
    
    return @{
        title = $item.title
        text = $item.description
        url = $item.url
        query = $item.searchQuery
    }
}

# Function to transform Website Monitor items
function Transform-WebsiteMonitorItem {
    param($item)
    
    return @{
        title = if ($item.title) { $item.title } else { $item.url }
        text = if ($item.text) { $item.text } elseif ($item.content) { $item.content } else { "" }
        url = $item.url
        changed = $item.changed
    }
}

# Process each dataset file
foreach ($file in $datasetFiles) {
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "Processing: $($file.Name)" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    
    try {
        # Load JSON data
        $jsonContent = Get-Content $file.FullName -Raw -Encoding UTF8
        $items = $jsonContent | ConvertFrom-Json
        
        if (-not ($items -is [Array])) {
            $items = @($items)
        }
        
        Write-Host "Loaded $($items.Count) items from file" -ForegroundColor White
        
        # Get source info
        $sourceInfo = Get-SourceInfo -filename $file.Name
        Write-Host "Source: $($sourceInfo.source_name) ($($sourceInfo.source_type))" -ForegroundColor White
        
        # Transform items based on source type
        $transformedItems = @()
        foreach ($item in $items) {
            try {
                $transformed = $null
                
                if ($sourceInfo.source_name -match 'reddit') {
                    $transformed = Transform-RedditItem -item $item
                }
                elseif ($sourceInfo.source_name -match 'linkedin') {
                    $transformed = Transform-LinkedInItem -item $item
                }
                elseif ($sourceInfo.source_name -match 'youtube') {
                    $transformed = Transform-YouTubeItem -item $item
                }
                elseif ($sourceInfo.source_name -match 'twitter') {
                    $transformed = Transform-TwitterItem -item $item
                }
                elseif ($sourceInfo.source_name -match 'google') {
                    $transformed = Transform-GoogleSearchItem -item $item
                }
                elseif ($sourceInfo.source_name -match 'monitor') {
                    $transformed = Transform-WebsiteMonitorItem -item $item
                }
                else {
                    # Generic fallback
                    $transformed = @{
                        title = if ($item.title) { $item.title } else { "Item" }
                        text = if ($item.text) { $item.text } elseif ($item.description) { $item.description } else { "" }
                        url = if ($item.url) { $item.url } elseif ($item.sourceUrl) { $item.sourceUrl } else { $null }
                    }
                }
                
                if ($transformed -and ($transformed.url -or $transformed.text)) {
                    $transformedItems += $transformed
                }
            }
            catch {
                Write-Host "  ⚠️  Error transforming item: $_" -ForegroundColor Yellow
            }
        }
        
        Write-Host "Transformed $($transformedItems.Count) valid items" -ForegroundColor White
        
        if ($transformedItems.Count -eq 0) {
            Write-Host "⚠️  No valid items to ingest, skipping..." -ForegroundColor Yellow
            $results += @{
                file = $file.Name
                status = 'skipped'
                items = 0
            }
            continue
        }
        
        # Create API request body
        $body = @{
            source_name = $sourceInfo.source_name
            source_type = $sourceInfo.source_type
            source_url = $null
            payload = @{
                items = $transformedItems
                dataset_file = $file.Name
            }
        } | ConvertTo-Json -Depth 10
        
        # Send to API
        $response = Invoke-WebRequest -Uri "$apiBase$($sourceInfo.endpoint)" `
            -Method POST `
            -Body $body `
            -ContentType "application/json" `
            -UseBasicParsing `
            -TimeoutSec 60
        
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Success! Ingested $($transformedItems.Count) items from $($file.Name)" -ForegroundColor Green
            $results += @{
                file = $file.Name
                status = 'success'
                items = $transformedItems.Count
            }
        }
        else {
            Write-Host "⚠️  Unexpected status code: $($response.StatusCode)" -ForegroundColor Yellow
            $results += @{
                file = $file.Name
                status = 'warning'
                items = $transformedItems.Count
            }
        }
    }
    catch {
        Write-Host "❌ Error: $_" -ForegroundColor Red
        $results += @{
            file = $file.Name
            status = 'error'
            error = $_.Exception.Message
        }
    }
    
    Start-Sleep -Milliseconds 500  # Small delay between files
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "INGESTION SUMMARY" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

$successful = ($results | Where-Object { $_.status -eq 'success' }).Count
$failed = ($results | Where-Object { $_.status -eq 'error' }).Count
$skipped = ($results | Where-Object { $_.status -eq 'skipped' }).Count
$totalItems = ($results | Where-Object { $_.status -eq 'success' } | Measure-Object -Property items -Sum).Sum

Write-Host "✅ Successful: $successful/$($results.Count)" -ForegroundColor Green
Write-Host "❌ Failed: $failed/$($results.Count)" -ForegroundColor $(if ($failed -gt 0) { 'Red' } else { 'Gray' })
Write-Host "⚠️  Skipped: $skipped/$($results.Count)" -ForegroundColor $(if ($skipped -gt 0) { 'Yellow' } else { 'Gray' })
Write-Host "📊 Total items ingested: $totalItems" -ForegroundColor Cyan

if ($failed -gt 0) {
    Write-Host "`n⚠️  Failed files:" -ForegroundColor Yellow
    foreach ($result in $results) {
        if ($result.status -eq 'error') {
            Write-Host "  - $($result.file): $($result.error)" -ForegroundColor Red
        }
    }
}

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "✅ INGESTION COMPLETE!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Green

Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Run normalization: POST http://localhost:8000/normalize" -ForegroundColor White
Write-Host "  2. Run classification: POST http://localhost:8000/classify" -ForegroundColor White
Write-Host "  3. View results: GET http://localhost:8000/benchmark" -ForegroundColor White
Write-Host "  4. Open dashboard: http://localhost:3000" -ForegroundColor White
Write-Host ""
