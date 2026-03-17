from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import benchmark, changes, classify, ingest, journey, n8n, normalize, persona, radar, reports, signals
from app.core.config import settings
from app.db.session import init_db


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Intel Partner Experience Intelligence Hub API",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(ingest.router, prefix="/ingest", tags=["ingest"])
    app.include_router(normalize.router, tags=["pipeline"])
    app.include_router(classify.router, tags=["pipeline"])
    app.include_router(radar.router, prefix="/radar", tags=["radar"])
    app.include_router(journey.router, prefix="/journey", tags=["journey"])
    app.include_router(persona.router, prefix="/persona", tags=["persona"])
    app.include_router(benchmark.router, tags=["benchmark"])
    app.include_router(signals.router, tags=["signals"])
    app.include_router(changes.router, tags=["changes"])
    app.include_router(reports.router, prefix="/reports", tags=["reports"])
    app.include_router(n8n.router, prefix="/n8n/webhook", tags=["n8n"])

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.on_event("startup")
    def on_startup() -> None:
        init_db()

    return app


app = create_app()
