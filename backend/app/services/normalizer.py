from datetime import datetime

from sqlalchemy.orm import Session

from app.models.entities import NormalizedRecord, RawSource
from app.schemas.common import NormalizeRequest
from app.services.scoring import score_confidence, score_importance


def normalize_record(db: Session, req: NormalizeRequest) -> NormalizedRecord:
    raw = db.get(RawSource, req.raw_source_id) if req.raw_source_id else None

    text = req.evidence_text.lower()
    competitor = req.competitor or "Intel"
    for candidate in ["amd", "nvidia", "qualcomm", "intel"]:
        if candidate in text:
            competitor = candidate.capitalize() if candidate != "nvidia" else "Nvidia"
            break

    evidence_strength = (req.evidence_strength or "medium").lower()
    if evidence_strength not in {"high", "medium", "weak"}:
        evidence_strength = "medium"

    record = NormalizedRecord(
        source_name=req.source_name,
        source_type=req.source_type,
        source_url=req.source_url,
        captured_at=datetime.utcnow(),
        raw_snapshot_path=req.raw_snapshot_path or (raw.source_url if raw else None),
        competitor=competitor,
        organization_name=req.organization_name or competitor,
        partner_type=req.partner_type or "Large OEM",
        role=req.role or "Product / Business Lead",
        journey_stage=req.journey_stage or "evaluate",
        theme=req.theme or "program clarity",
        signal_type=req.signal_type or "public evidence",
        evidence_strength=evidence_strength,
        title=req.title,
        evidence_text=req.evidence_text,
        summary=req.summary or req.evidence_text[:300],
        tags=req.tags or ["auto-normalized"],
        implication_for_intel="Improve speed-to-value and clarity in partner onboarding.",
    )
    if req.implication_for_intel:
        record.implication_for_intel = req.implication_for_intel

    # Handle evidence_strength as either Enum or string
    evidence_strength_val = record.evidence_strength.value if hasattr(record.evidence_strength, 'value') else str(record.evidence_strength)
    
    record.importance_score = score_importance(
        frequency=1,
        corroborating_sources=1,
        evidence_strength_level=evidence_strength_val,
        captured_at=record.captured_at,
        role=record.role,
    )
    record.confidence_score = score_confidence(corroborating_sources=1, evidence_strength_level=evidence_strength_val)

    db.add(record)
    db.commit()
    db.refresh(record)
    return record
