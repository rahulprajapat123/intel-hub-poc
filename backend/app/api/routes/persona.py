from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.common import PersonaAskRequest
from app.services.persona import ask_persona

router = APIRouter()


@router.post("/ask")
async def persona_ask(req: PersonaAskRequest, db: Session = Depends(get_db)):
    return await ask_persona(db, req.persona, req.question)
