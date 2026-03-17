from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.radar import run_radar

router = APIRouter()


@router.post("/run")
async def radar_run(db: Session = Depends(get_db)):
    return await run_radar(db)
