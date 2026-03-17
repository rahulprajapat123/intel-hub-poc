from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.classifier import classify_evidence, classify_recent_records, classify_record

router = APIRouter()


@router.post("/classify")
async def classify(payload: dict, db: Session = Depends(get_db)):
    if payload.get("record_id"):
        return await classify_record(db, payload["record_id"])
    if payload.get("run_recent"):
        return await classify_recent_records(db, int(payload.get("limit", 25)))
    return await classify_evidence(payload.get("text", ""))
