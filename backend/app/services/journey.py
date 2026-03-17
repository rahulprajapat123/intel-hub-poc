from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.entities import NormalizedRecord


def run_journey_map(db: Session) -> dict:
    rows = (
        db.query(
            NormalizedRecord.journey_stage,
            NormalizedRecord.role,
            func.avg(NormalizedRecord.importance_score).label("avg_importance"),
            func.count(NormalizedRecord.id).label("count"),
        )
        .group_by(NormalizedRecord.journey_stage, NormalizedRecord.role)
        .all()
    )
    return {
        "heatmap": [
            {
                "journey_stage": r.journey_stage,
                "role": r.role,
                "severity": round(float(r.avg_importance or 0), 3),
                "count": r.count,
            }
            for r in rows
        ]
    }
