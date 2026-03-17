# Environment Variable Plan

## Core runtime
- `APP_NAME`: API title
- `APP_ENV`: environment name
- `LOG_LEVEL`: logging verbosity

## Database
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`
- `DATABASE_URL`

## API / UI integration
- `API_HOST`, `API_PORT`
- `CORS_ORIGINS`
- `NEXT_PUBLIC_API_BASE_URL`

## LLM providers
- `LLM_PROVIDER`: `mock|openai|anthropic`
- `OPENAI_API_KEY`, `OPENAI_MODEL`
- `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`

## Ingestion connector credentials
- `GOOGLE_ALERTS_EMAIL_INBOX`
- `TALKWALKER_RSS_URL`
- `VISUALPING_WEBHOOK_SECRET`
- `BROWSE_AI_API_KEY`
- `APIFY_API_TOKEN`
- `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT`
- `SEC_EDGAR_USER_AGENT`
- `YOUTUBE_API_KEY`

## Manual fallback import paths
- `LINKEDIN_IMPORT_DIR`
- `CRN_IMPORT_DIR`

## Scheduler
- `ENABLE_SCHEDULER`
- `SCHEDULER_INTERVAL_MINUTES`

## Secret handling guidance
- Use `.env` locally copied from `.env.example`.
- Do not commit real keys.
- For production, inject via orchestrator secret manager.
