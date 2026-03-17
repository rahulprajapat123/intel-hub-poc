from __future__ import annotations

import uuid

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.adapters.llm.factory import get_llm_client
from app.models.entities import NormalizedRecord
from app.services.scoring import score_confidence, score_importance


def _apply_classification(record: NormalizedRecord, result: dict) -> None:
    record.competitor = result.get("competitor") or record.competitor
    record.organization_name = result.get("organization_name") or record.organization_name
    record.partner_type = result.get("partner_type") or record.partner_type
    record.role = result.get("role") or record.role
    record.journey_stage = result.get("journey_stage") or record.journey_stage
    record.theme = result.get("theme") or record.theme
    record.signal_type = result.get("signal_type") or record.signal_type
    if result.get("evidence_strength") in {"high", "medium", "weak"}:
        record.evidence_strength = result["evidence_strength"]
    record.summary = result.get("summary") or record.summary
    if result.get("implication_for_intel"):
        record.implication_for_intel = result["implication_for_intel"]

    # Handle evidence_strength as either Enum or string
    evidence_strength_val = record.evidence_strength.value if hasattr(record.evidence_strength, 'value') else str(record.evidence_strength)
    
    record.importance_score = score_importance(
        frequency=1,
        corroborating_sources=2,
        evidence_strength_level=evidence_strength_val,
        captured_at=record.captured_at,
        role=record.role,
    )
    record.confidence_score = score_confidence(
        corroborating_sources=2,
        evidence_strength_level=evidence_strength_val,
    )


async def classify_evidence(text: str) -> dict:
    client = get_llm_client()
    return await client.classify(text)


async def classify_record(db: Session, record_id: str) -> dict:
    client = get_llm_client()
    record = db.get(NormalizedRecord, uuid.UUID(record_id))
    if not record:
        return {"status": "not_found", "record_id": record_id}

    result = await client.classify(record.evidence_text)
    _apply_classification(record, result)
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "status": "classified",
        "record_id": str(record.id),
        "theme": record.theme,
        "signal_type": record.signal_type,
        "importance_score": record.importance_score,
        "confidence_score": record.confidence_score,
    }


async def classify_recent_records(db: Session, limit: int = 25) -> dict:
    client = get_llm_client()
    rows = db.query(NormalizedRecord).order_by(desc(NormalizedRecord.captured_at)).limit(limit).all()
    updated: list[str] = []
    for row in rows:
        result = await client.classify(row.evidence_text)
        _apply_classification(row, result)
        db.add(row)
        updated.append(str(row.id))
    db.commit()
    return {"status": "ok", "updated_count": len(updated), "record_ids": updated}
