# Intel Partner Experience Intelligence Hub (POC)

Unified platform to benchmark Intel partner experience vs AMD, Nvidia, Qualcomm, detect friction, monitor changes, mine ecosystem signals, and run evidence-grounded persona simulations.

## 🚀 Quick Links
- **[Local Setup](#6-local-run-docker-compose)** - Run locally with Docker
- **[Deployment Guide](DEPLOY.md)** - Deploy to Vercel + Railway
- **[Full Deployment Docs](DEPLOYMENT_GUIDE.md)** - Complete deployment instructions
- **[API Documentation](#9-key-api-endpoints)** - API endpoints
- **[n8n Workflows](N8N_QUICKSTART.md)** - Automation setup

## 1) Architecture (brief)
- Frontend: Next.js + TypeScript dashboard
- Backend: FastAPI + SQLAlchemy services + adapter registry
- Database: PostgreSQL
- Orchestration: n8n workflow automation
- Storage pattern: raw source snapshots + normalized evidence records
- LLM abstraction: provider switch (`mock`, `openai`, `anthropic`) with shared contracts

## 2) Folder Structure
```text
.
+- backend/
�  +- app/
�  �  +- api/routes/              # REST endpoints
�  �  +- adapters/
�  �  �  +- ingestion/            # source connectors + stubs
�  �  �  +- llm/                  # provider adapters
�  �  +- core/                    # settings
�  �  +- db/                      # session/base
�  �  +- models/                  # SQLAlchemy entities
�  �  +- prompts/                 # LLM prompt templates
�  �  +- schemas/                 # request/response schemas
�  �  +- services/                # business logic
�  +- alembic/                    # migrations
�  +- scripts/                    # seed scripts
+- frontend/
�  +- src/app/(dashboard)/        # overview, benchmark, personas, journey, radar, signals, reports
+- n8n/                           # workflow JSON outlines
+- docs/                          # architecture/env/n8n specs
+- samples/                       # seed csv + API examples
+- data/                          # raw/manual/export runtime files
+- docker-compose.yml
+- .env.example
```

## 3) Implemented Modules
- Competitive Intelligence Hub: `/benchmark`, filters + score outputs
- Synthetic Persona Simulator: `/persona/ask` using retrieved evidence snippets
- Partner Journey Friction Mapper: `/journey/run` returns heatmap payload
- Competitor Change Radar: `/radar/run` + `/changes`
- Voice-of-Ecosystem Signal Miner: `/ingest/reddit`, `/signals`

## 4) Unified Taxonomy in DB
`normalized_records` includes:
- id, source_name, source_type, source_url, captured_at, raw_snapshot_path
- competitor, organization_name, partner_type, role, journey_stage, theme, signal_type
- evidence_strength, title, evidence_text, summary, tags
- change_detected, previous_version_id, importance_score, implication_for_intel, confidence_score

## 5) Database Schema
Tables created via Alembic migration:
- `raw_sources`
- `source_snapshots`
- `normalized_records`
- `change_events`
- `persona_queries`
- `reports`
- `jobs`
- `workflow_runs`
- `sources_config`

Migration file: `backend/alembic/versions/0001_initial.py`

## 6) Local Run (Docker Compose)
1. Copy env file:
```bash
cp .env.example .env
```
2. Start stack (postgres, backend, frontend only):
```bash
docker compose up --build
```
> **Note**: This project now uses an external n8n cloud instance. The local n8n container has been removed. See [N8N_CLOUD_SETUP.md](N8N_CLOUD_SETUP.md) for details.

3. Backend docs:
- `http://localhost:8000/docs`
- Test n8n connection: `http://localhost:8000/n8n/test-connection`
4. Frontend:
- `http://localhost:3000/overview`
5. n8n cloud:
- See `.env` file for n8n cloud configuration

## 7) Non-Docker Run (optional)
Backend:
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Frontend:
```bash
cd frontend
npm install
npm run dev
```

## 8) Migrations + Seed
```bash
cd backend
alembic upgrade head
python scripts/seed_data.py
```
Sample seed CSV: `samples/normalized_records_seed.csv`

## 9) Key API Endpoints
- `POST /ingest/source`
- `POST /ingest/apify`
- `POST /ingest/reddit`
- `POST /ingest/webpage`
- `POST /normalize`
- `POST /classify`
- `POST /radar/run`
- `POST /journey/run`
- `POST /persona/ask`
- `GET /benchmark`
- `GET /signals`
- `GET /changes`
- `GET /reports/benchmark`
- `GET /reports/latest/markdown`
- `GET /reports/latest/csv`
- `POST /n8n/webhook/daily-monitoring`
- `POST /n8n/webhook/weekly-digest`
- `POST /n8n/webhook/community-signals`

Examples: `samples/api_examples.json`

## 10) Scoring Model
Implemented in `backend/app/services/scoring.py`.
- Importance score factors:
  - frequency
  - recency
  - evidence strength
  - corroborating sources
  - role criticality
- Confidence score factors:
  - corroborating sources
  - evidence strength

## 11) Adapter Status and TODOs
Implemented and working:
- ✅ **SEC EDGAR**: Fetches regulatory filings (10-K, 10-Q, 8-K) for Intel, AMD, Nvidia, Qualcomm, and other tech companies. See [SEC_EDGAR_GUIDE.md](SEC_EDGAR_GUIDE.md)
- Working scaffold adapters: Apify, BeautifulSoup, Playwright, Reddit PRAW, Wayback, CRN, Generic Webpage

Stub adapters (to be implemented):
- Google Alerts, Talkwalker, Visualping, Browse AI, Scrapy, YouTube, LinkedIn, PDF report, generic crawler

TODO wiring points:
- `backend/app/adapters/ingestion/apify_adapter.py`:
  - set `APIFY_API_TOKEN`
  - implement actor run + dataset retrieval
- `backend/app/adapters/ingestion/reddit_adapter.py`:
  - set `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT`
  - add PRAW fetch + pagination + rate limits
- `backend/app/adapters/ingestion/playwright_adapter.py`:
  - implement navigation + extraction strategy
- `backend/app/adapters/llm/openai_provider.py`:
  - set `OPENAI_API_KEY`
  - implement structured JSON calls
- `backend/app/adapters/llm/anthropic_provider.py`:
  - set `ANTHROPIC_API_KEY`
  - implement structured JSON calls

Manual fallback paths:
- LinkedIn imports: `data/manual/linkedin`
- CRN/manual feeds: `data/manual/crn`

## 12) n8n Workflow Spec
- Design doc: `docs/n8n-workflows.md`
- JSON outline: `n8n/daily-monitoring-outline.json`

## 13) Phased Extensibility Map
- Phase 1 (done in scaffold): schema + ingestion framework + normalized storage + benchmark UI
- Phase 2 (scaffolded): radar + community signals + classify endpoint
- Phase 3 (scaffolded): persona + journey + reports
- Phase 4 (scaffolded): n8n webhook integration + retry/alert placeholders

## 14) Notes
- This is intentionally a production-style scaffold, not full production completion.
- Connectors and LLM providers are modular and can be enabled independently via settings + `sources_config`.
