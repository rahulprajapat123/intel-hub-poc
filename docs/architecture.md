# Architecture Overview

## Why this stack
- FastAPI + PostgreSQL gives fast schema-first iteration and strong OpenAPI support.
- Next.js + TypeScript keeps the dashboard modular and easy to extend.
- Lightweight DB-backed jobs/workflow tables avoid premature complexity while still supporting scheduled and repeated runs.
- n8n handles orchestration and retries while backend owns normalization, scoring, persistence, and reporting logic.

## System components
- `frontend`: Next.js dashboard for Overview, Benchmark, Personas, Journey, Radar, Signals, Reports.
- `backend`: FastAPI API, ingestion adapters, normalization, scoring, radar/journey/persona services.
- `postgres`: primary storage for raw, normalized, analytical, and workflow entities.
- `n8n`: external orchestrator for daily/weekly automation and connector triggering.

## Data flow
1. n8n or UI calls ingest endpoint.
2. Ingestion adapter collects source payload or uses manual/import stub.
3. Raw source + snapshot are stored.
4. Normalizer writes unified taxonomy fields into `normalized_records`.
5. Classifier/LLM enriches tags and implications.
6. Radar and journey jobs aggregate signals.
7. Persona asks are grounded from retrieved evidence.
8. Reports generate markdown/csv export artifacts.

## Modularity / toggles
- Source-level toggles in `sources_config.enabled`.
- Adapter registry allows plugging new connectors without touching core pipeline.
- LLM provider selected by `LLM_PROVIDER` (`mock`, `openai`, `anthropic`).

## Phase plan
- Phase 1: schema + ingest + normalize + benchmark.
- Phase 2: change radar + community signals + LLM classification.
- Phase 3: persona grounding + journey friction + reports.
- Phase 4: n8n productionization + retry/alert hardening + demo polish.
