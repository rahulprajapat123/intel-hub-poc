from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.journey import run_journey_map

router = APIRouter()


@router.post("/run")
def journey_run(db: Session = Depends(get_db)):
    return run_journey_map(db)
