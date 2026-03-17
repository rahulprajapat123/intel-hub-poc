# n8n Workflow Design (Detailed)

## Scope
This defines orchestration for:
- Daily monitoring
- Weekly digest generation
- Community signal collection
- Scraper triggering
- Normalization + classification
- Reporting exports

## System boundary
- n8n handles: scheduling, fan-out/fan-in, retries, routing, alerting
- Backend handles: ingestion adapters, normalization storage, LLM classification, scoring, radar/journey/persona/report generation

## Shared runtime variables (n8n)
- `BACKEND_BASE_URL` (example `http://backend:8000`)
- `APIFY_API_TOKEN`
- `APIFY_ACTOR_ID_COMPETITOR`
- `APIFY_ACTOR_ID_CRAWL`
- `GOOGLE_ALERTS_RSS_URL`
- `TALKWALKER_RSS_URL`
- `CRN_FEED_URL`
- `N8N_ALERT_WEBHOOK` (optional Slack/Teams/email bridge)

## Workflow A: Daily Monitoring
Goal: ingest competitor/public updates and create daily radar events.

### Node map
1. `cron_daily_0600`
2. `set_run_context`
3. `fetch_google_alerts_rss` (HTTP GET)
4. `fetch_talkwalker_rss` (HTTP GET)
5. `fetch_crn_feed` (HTTP GET)
6. `trigger_apify_competitor_actor` (HTTP POST)
7. `wait_apify_run`
8. `fetch_apify_dataset`
9. `normalize_feed_items` (Code/Function)
10. `ingest_google_alerts` -> `POST /ingest/source`
11. `ingest_talkwalker` -> `POST /ingest/source`
12. `ingest_crn` -> `POST /ingest/crn`
13. `ingest_apify` -> `POST /ingest/apify`
14. `classify_recent` -> `POST /classify` `{ "run_recent": true, "limit": 50 }`
15. `run_radar` -> `POST /radar/run`
16. `log_workflow_run` -> `POST /n8n/webhook/daily-monitoring`
17. `notify_failure` (Error trigger path)

### Retry strategy
- HTTP nodes retry: 3 attempts, exponential backoff (30s, 90s, 180s)
- APIFY polling timeout: 20 min
- On partial failure: continue + include error list in run log payload

## Workflow B: Weekly Digest Generation
Goal: produce weekly snapshot and ready-to-share digest exports.

### Node map
1. `cron_weekly_monday_0800`
2. `set_week_window`
3. `run_radar` -> `POST /radar/run`
4. `run_journey` -> `POST /journey/run`
5. `classify_recent` -> `POST /classify` `{ "run_recent": true, "limit": 100 }`
6. `generate_benchmark_report` -> `GET /reports/benchmark`
7. `fetch_markdown_report` -> `GET /reports/latest/markdown`
8. `fetch_csv_report` -> `GET /reports/latest/csv`
9. `fetch_opportunities` -> `GET /reports/opportunities?limit=15`
10. `compose_digest_payload` (Code/Function)
11. `log_workflow_run` -> `POST /n8n/webhook/weekly-digest`
12. `send_digest` (Email/Slack/Teams optional)

## Workflow C: Community Signal Collection
Goal: ingest Reddit and manual community imports; refresh signal clusters.

### Node map
1. `cron_daily_1200`
2. `reddit_hardware` -> `POST /ingest/reddit` with subreddit payload
3. `reddit_sysadmin` -> `POST /ingest/reddit`
4. `import_blind_manual` (Read file / webhook intake)
5. `import_fishbowl_manual` (Read file / webhook intake)
6. `ingest_blind` -> `POST /ingest/source`
7. `ingest_fishbowl` -> `POST /ingest/source`
8. `classify_recent` -> `POST /classify` `{ "run_recent": true, "limit": 60 }`
9. `refresh_signals` -> `GET /signals`
10. `log_workflow_run` -> `POST /n8n/webhook/community-signals`

## Workflow D: Scraper Trigger + Normalize + Classify
Goal: on-demand crawl and classify target pages.

### Trigger options
- Manual trigger in n8n
- Webhook trigger from UI/tooling (`/webhook/scrape-on-demand`)

### Node map
1. `manual_or_webhook_trigger`
2. `expand_url_targets` (Code)
3. `playwright_ingest` -> `POST /ingest/webpage` with `source_name=playwright`
4. `generic_webpage_ingest` -> `POST /ingest/webpage` with `source_name=webpage`
5. `wayback_compare` -> `POST /ingest/wayback`
6. `classify_recent` -> `POST /classify` `{ "run_recent": true, "limit": 80 }`
7. `run_radar` -> `POST /radar/run`
8. `log_run` -> `POST /n8n/webhook/daily-monitoring` (trigger_source: scrape-on-demand)

## Workflow E: Reporting Pipeline
Goal: compile digest artifacts and exportable files.

### Node map
1. `cron_weekly_report_pack`
2. `fetch_benchmark` -> `GET /benchmark`
3. `fetch_changes` -> `GET /changes`
4. `fetch_signals` -> `GET /signals`
5. `fetch_opportunities` -> `GET /reports/opportunities`
6. `generate_markdown` (Code template)
7. `generate_csv` (Spreadsheet File node / Code)
8. `store_artifacts` (S3/Drive/Local)
9. `deliver_report` (email/slack)
10. `log_workflow_run` -> `POST /n8n/webhook/weekly-digest`

## Failure handling pattern (all workflows)
- Use global Error Trigger workflow
- Capture failed node, workflow id/name, execution id, payload excerpt
- Post to `N8N_ALERT_WEBHOOK`
- Also call backend run-log webhook with `status=failed`

## Idempotency guidance
- Include `run_id` and `source_batch_id` in all webhook payloads
- Backend should treat repeated `run_id` as replay-safe
- For re-run, set `replay=true` in payload metadata
