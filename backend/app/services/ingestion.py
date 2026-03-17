import json
from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.adapters.ingestion.common import stable_hash
from app.adapters.ingestion.crn_adapter import CRNAdapter
from app.adapters.ingestion.generic_webpage_adapter import GenericWebpageAdapter
from app.adapters.ingestion.import_adapters import (
    BrowseAIAdapter,
    GoogleAlertsAdapter,
    LinkedInImportAdapter,
    TalkwalkerAlertsAdapter,
    VisualpingAdapter,
    YouTubeImportAdapter,
)
from app.adapters.ingestion.apify_adapter import ApifyAdapter
from app.adapters.ingestion.bs4_adapter import BS4Adapter
from app.adapters.ingestion.playwright_adapter import PlaywrightAdapter
from app.adapters.ingestion.reddit_adapter import RedditAdapter
from app.adapters.ingestion.sec_edgar_adapter import SECEdgarAdapter
from app.adapters.ingestion.stubs import get_stubbed_connectors
from app.adapters.ingestion.wayback_adapter import WaybackAdapter
from app.models.entities import RawSource, SourceSnapshot
from app.schemas.common import IngestRequest
from app.schemas.common import NormalizeRequest
from app.services.normalizer import normalize_record

DATA_ROOT = Path("/data") if Path("/data").exists() else Path("data")


class IngestionService:
    def __init__(self) -> None:
        self.adapters = get_stubbed_connectors()
        self.adapters.update(
            {
                "google_alerts": GoogleAlertsAdapter(),
                "talkwalker_alerts": TalkwalkerAlertsAdapter(),
                "visualping": VisualpingAdapter(),
                "browse_ai": BrowseAIAdapter(),
                "linkedin": LinkedInImportAdapter(),
                "youtube": YouTubeImportAdapter(),
                "apify": ApifyAdapter(),
                "playwright": PlaywrightAdapter(),
                "webpage": GenericWebpageAdapter(),
                "beautifulsoup": BS4Adapter(),
                "reddit_praw": RedditAdapter(),
                "crn": CRNAdapter(),
                "wayback": WaybackAdapter(),
                "sec_edgar": SECEdgarAdapter(),
            }
        )

    async def ingest(self, db: Session, req: IngestRequest) -> dict:
        source_name = req.source_name or "manual"
        adapter = self.adapters.get(source_name)
        records = (
            await adapter.ingest({**req.payload, "source_type": req.source_type, "source_url": req.source_url})
            if adapter
            else [
                {
                    "source_name": source_name,
                    "source_type": req.source_type,
                    "source_url": req.source_url,
                    "evidence_text": "No adapter found; stored raw payload only.",
                    "raw": req.payload,
                }
            ]
        )

        raw = RawSource(source_name=source_name, source_type=req.source_type, source_url=req.source_url, raw_payload=req.payload)
        db.add(raw)
        db.commit()
        db.refresh(raw)

        ts = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
        snapshot_dir = DATA_ROOT / "raw" / source_name
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        snapshot_path = snapshot_dir / f"{ts}-{raw.id}.json"
        snapshot_json = json.dumps(records, indent=2, ensure_ascii=False)
        snapshot_path.write_text(snapshot_json, encoding="utf-8")

        snap = SourceSnapshot(raw_source_id=raw.id, raw_snapshot_path=str(snapshot_path), content_hash=stable_hash(snapshot_json))
        db.add(snap)
        db.commit()

        normalized_ids: list[str] = []
        for item in records:
            text = item.get("evidence_text")
            if not text:
                continue
            normalized = normalize_record(
                db,
                NormalizeRequest(
                    raw_source_id=str(raw.id),
                    raw_snapshot_path=str(snapshot_path),
                    source_name=item.get("source_name", source_name),
                    source_type=item.get("source_type", req.source_type),
                    source_url=item.get("source_url", req.source_url),
                    title=item.get("title"),
                    evidence_text=text,
                    competitor=item.get("competitor"),
                    organization_name=item.get("organization_name"),
                    partner_type=item.get("partner_type"),
                    role=item.get("role"),
                    journey_stage=item.get("journey_stage"),
                    theme=item.get("theme"),
                    signal_type=item.get("signal_type"),
                    evidence_strength=item.get("evidence_strength"),
                    summary=item.get("summary"),
                    tags=item.get("tags", []),
                    implication_for_intel=item.get("implication_for_intel"),
                ),
            )
            normalized_ids.append(str(normalized.id))

        return {
            "raw_source_id": str(raw.id),
            "snapshot_path": str(snapshot_path),
            "record_count": len(records),
            "normalized_count": len(normalized_ids),
            "normalized_ids": normalized_ids,
            "records": records,
        }
