# n8n Webhook Contracts

All payloads should include:
- `run_id` (string, UUID recommended)
- `workflow_name` (string)
- `trigger_source` (cron|manual|webhook|retry)
- `status` (received|running|completed|failed)
- `started_at` (ISO datetime)
- `finished_at` (ISO datetime, optional)
- `stats` (object, optional)
- `errors` (array, optional)
- `metadata` (object, optional)

## 1) POST /n8n/webhook/daily-monitoring
### Request
```json
{
  "run_id": "7bf7a877-2a85-4c24-9507-b8e47fbf07cb",
  "workflow_name": "daily-competitor-monitoring",
  "trigger_source": "cron",
  "status": "completed",
  "started_at": "2026-03-15T06:00:00Z",
  "finished_at": "2026-03-15T06:12:31Z",
  "stats": {
    "sources_attempted": 6,
    "sources_succeeded": 5,
    "records_ingested": 184,
    "records_normalized": 184,
    "records_classified": 178,
    "radar_events_generated": 21
  },
  "errors": [
    {"node": "fetch_google_alerts_rss", "message": "HTTP 429", "retry_count": 2}
  ],
  "metadata": {
    "window": "last_24h",
    "source_batch_id": "batch-20260315-a"
  }
}
```
### Response
```json
{
  "status": "accepted",
  "workflow_run_id": "<uuid>"
}
```

## 2) POST /n8n/webhook/weekly-digest
### Request
```json
{
  "run_id": "7f4f0ccf-b91f-424f-bf15-ef5ed6e5fbbe",
  "workflow_name": "weekly-intelligence-digest",
  "trigger_source": "cron",
  "status": "completed",
  "started_at": "2026-03-16T08:00:00Z",
  "finished_at": "2026-03-16T08:06:54Z",
  "stats": {
    "changes_count": 64,
    "signal_themes_count": 12,
    "opportunities_count": 15
  },
  "metadata": {
    "report_markdown_url": "internal://reports/latest/markdown",
    "report_csv_url": "internal://reports/latest/csv"
  }
}
```
### Response
```json
{
  "status": "accepted",
  "workflow_run_id": "<uuid>"
}
```

## 3) POST /n8n/webhook/community-signals
### Request
```json
{
  "run_id": "ebd8f670-fbe9-4766-8e7f-e674ac88c487",
  "workflow_name": "community-signals",
  "trigger_source": "cron",
  "status": "completed",
  "started_at": "2026-03-15T12:00:00Z",
  "finished_at": "2026-03-15T12:04:44Z",
  "stats": {
    "subreddits": ["hardware", "sysadmin"],
    "records_ingested": 73,
    "records_classified": 73
  },
  "metadata": {
    "manual_imports": ["blind.json", "fishbowl.json"]
  }
}
```
### Response
```json
{
  "status": "accepted",
  "workflow_run_id": "<uuid>"
}
```

## Backend ingestion endpoint payload contracts used by n8n

## POST /ingest/source
```json
{
  "source_name": "google_alerts",
  "source_type": "alert",
  "source_url": "https://www.google.com/alerts/feeds/...",
  "payload": {
    "rss_url": "https://www.google.com/alerts/feeds/..."
  }
}
```

## POST /ingest/apify
```json
{
  "source_name": "apify",
  "source_type": "api",
  "payload": {
    "actor_id": "apify/actor-id",
    "run_input": {"startUrls": [{"url": "https://example.com"}]},
    "max_items": 100
  }
}
```

## POST /ingest/reddit
```json
{
  "source_name": "reddit_praw",
  "source_type": "community",
  "payload": {
    "subreddit": "hardware",
    "listing": "top",
    "limit": 25,
    "time_filter": "week"
  }
}
```

## POST /ingest/webpage
```json
{
  "source_name": "playwright",
  "source_type": "scrape",
  "source_url": "https://www.intel.com/content/www/us/en/partner/overview.html",
  "payload": {
    "wait_ms": 1500
  }
}
```

## POST /classify
### Batch classify
```json
{ "run_recent": true, "limit": 100 }
```
### Single record
```json
{ "record_id": "<normalized_record_uuid>" }
```
