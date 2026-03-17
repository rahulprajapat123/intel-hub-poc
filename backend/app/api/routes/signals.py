from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import NormalizedRecord

router = APIRouter()


@router.get("/signals")
def get_signals(db: Session = Depends(get_db)):
    grouped = db.query(NormalizedRecord.theme, func.count(NormalizedRecord.id)).group_by(NormalizedRecord.theme).order_by(func.count(NormalizedRecord.id).desc()).all()
    return {"themes": [{"theme": g[0], "count": g[1]} for g in grouped]}
