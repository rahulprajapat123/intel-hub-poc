from __future__ import annotations

from datetime import datetime

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models.entities import ChangeEvent, NormalizedRecord
from app.services.change_significance import score_change_significance


def _previous_record(db: Session, record: NormalizedRecord) -> NormalizedRecord | None:
    q = db.query(NormalizedRecord).filter(NormalizedRecord.competitor == record.competitor)
    if record.source_url:
        q = q.filter(NormalizedRecord.source_url == record.source_url)
    return q.filter(NormalizedRecord.id != record.id).order_by(desc(NormalizedRecord.captured_at)).first()


async def run_radar(db: Session) -> dict:
    latest = db.query(NormalizedRecord).order_by(desc(NormalizedRecord.captured_at)).limit(50).all()
    generated = 0

    for record in latest:
        if record.change_detected:
            continue

        previous = _previous_record(db, record)
        previous_text = previous.evidence_text if previous else ''
        evidence_strength = record.evidence_strength.value if hasattr(record.evidence_strength, 'value') else str(record.evidence_strength or 'medium')
        context = {
            'competitor': record.competitor,
            'theme': record.theme,
            'role': record.role,
            'signal_type': record.signal_type,
            'evidence_strength': evidence_strength,
            'current_evidence_text': record.evidence_text,
            'previous_evidence_text': previous_text,
            'captured_at': record.captured_at,
            'corroboration': 2,
        }
        significance = await score_change_significance(context)

        if previous:
            change_summary = f"{record.competitor} changed '{record.theme}' signal content versus previous snapshot."
            record.previous_version_id = previous.id
        else:
            change_summary = f"New {record.competitor} signal detected in '{record.theme}'."

        event = ChangeEvent(
            normalized_record_id=record.id,
            competitor=record.competitor,
            change_summary=change_summary,
            significance_score=significance['significance_score'],
            detected_at=datetime.utcnow(),
        )

        if significance.get('implication_for_intel'):
            record.implication_for_intel = significance['implication_for_intel']
        record.change_detected = True
        db.add(event)
        generated += 1

    db.commit()
    return {'generated_events': generated}
