from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import NormalizedRecord

router = APIRouter()


@router.get("/benchmark")
def get_benchmark(
    competitor: str | None = Query(default=None),
    role: str | None = Query(default=None),
    partner_type: str | None = Query(default=None),
    journey_stage: str | None = Query(default=None),
    theme: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(NormalizedRecord)
    if competitor:
        q = q.filter(NormalizedRecord.competitor == competitor)
    if role:
        q = q.filter(NormalizedRecord.role == role)
    if partner_type:
        q = q.filter(NormalizedRecord.partner_type == partner_type)
    if journey_stage:
        q = q.filter(NormalizedRecord.journey_stage == journey_stage)
    if theme:
        q = q.filter(NormalizedRecord.theme == theme)

    items = q.order_by(desc(NormalizedRecord.importance_score), desc(NormalizedRecord.captured_at)).limit(200).all()
    return {"items": [{
        "id": str(i.id),
        "competitor": i.competitor,
        "role": i.role,
        "partner_type": i.partner_type,
        "journey_stage": i.journey_stage,
        "theme": i.theme,
        "signal_type": i.signal_type,
        "importance_score": i.importance_score,
        "confidence_score": i.confidence_score,
        "source_url": i.source_url,
        "evidence_text": i.evidence_text,
    } for i in items]}
