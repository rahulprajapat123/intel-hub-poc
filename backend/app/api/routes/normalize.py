from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.common import NormalizeRequest
from app.services.normalizer import normalize_record

router = APIRouter()


@router.post("/normalize")
def normalize(req: NormalizeRequest, db: Session = Depends(get_db)):
    rec = normalize_record(db, req)
    return {"id": str(rec.id), "importance_score": rec.importance_score, "confidence_score": rec.confidence_score}
