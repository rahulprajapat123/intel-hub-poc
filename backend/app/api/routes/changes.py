from fastapi import APIRouter, Depends
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import ChangeEvent

router = APIRouter()


@router.get("/changes")
def get_changes(db: Session = Depends(get_db)):
    rows = db.query(ChangeEvent).order_by(desc(ChangeEvent.detected_at)).limit(100).all()
    return {"items": [{
        "id": str(r.id),
        "competitor": r.competitor,
        "change_summary": r.change_summary,
        "significance_score": r.significance_score,
        "detected_at": r.detected_at,
    } for r in rows]}
