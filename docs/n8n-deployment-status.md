# n8n Integration Status

## What was validated
- `POST /ingest/source` works locally for SEC EDGAR and returns `record_count`, `normalized_count`, and normalized record ids.
- `POST /classify` works locally with `{"run_recent": true}` and returns `updated_count`.
- `GET /reports/opportunities`, `GET /signals`, and `POST /journey/run` respond successfully from the running backend.
- n8n workflow JSON files are valid JSON and aligned to the backend contracts under `/n8n/webhook/*`.

## What was fixed
- Backend n8n routes now mount under `/n8n`, so these documented endpoints are real:
  - `GET /n8n/test-connection`
  - `POST /n8n/trigger`
  - `POST /n8n/webhook/daily-monitoring`
  - `POST /n8n/webhook/weekly-digest`
  - `POST /n8n/webhook/community-signals`
- Radar processing now handles `evidence_strength` safely when SQLAlchemy returns a string instead of an enum object.
- The n8n client now uses the documented `X-N8N-API-KEY` header for management API calls and uses `N8N_TRIGGER_URL` for workflow execution.

## Credentials and endpoint findings
- The supplied n8n API token returned HTTP `401 Unauthorized` against `https://sahajk2089.app.n8n.cloud/api/v1/workflows/fBXjxdFDRi642o4k`.
- That means one of these is true:
  - the token is invalid or expired, or
  - the workspace plan does not allow public API access.
- A production webhook URL is still required in `N8N_TRIGGER_URL` if the backend should trigger n8n directly.
- `TALKWALKER_RSS_URL` must be an actual RSS feed URL, not the Talkwalker management page.

## Workflow files to import
- `n8n/intel-hub-daily-monitoring.json`
- `n8n/intel-hub-weekly-digest.json`
- `n8n/intel-hub-community-signals.json`

## Deployment note
Use Railway for the FastAPI backend and Vercel for the Next.js frontend. Set the backend public URL into both:
- Railway backend env: `N8N_TRIGGER_URL`, `N8N_BASE_URL`, `N8N_WORKFLOW_ID`, `N8N_API_TOKEN` if applicable
- Vercel frontend env: `NEXT_PUBLIC_API_BASE_URL`
