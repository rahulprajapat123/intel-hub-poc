from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.common import IngestRequest
from app.services.ingestion import IngestionService

router = APIRouter()
service = IngestionService()


@router.post("/source")
async def ingest_source(req: IngestRequest, db: Session = Depends(get_db)):
    return await service.ingest(db, req)


@router.post("/apify")
async def ingest_apify(req: IngestRequest, db: Session = Depends(get_db)):
    req.source_name = "apify"
    return await service.ingest(db, req)


@router.post("/reddit")
async def ingest_reddit(req: IngestRequest, db: Session = Depends(get_db)):
    req.source_name = "reddit_praw"
    return await service.ingest(db, req)


@router.post("/crn")
async def ingest_crn(req: IngestRequest, db: Session = Depends(get_db)):
    req.source_name = "crn"
    return await service.ingest(db, req)


@router.post("/wayback")
async def ingest_wayback(req: IngestRequest, db: Session = Depends(get_db)):
    req.source_name = "wayback"
    return await service.ingest(db, req)


@router.post("/webpage")
async def ingest_webpage(req: IngestRequest, db: Session = Depends(get_db)):
    req.source_name = req.source_name or "webpage"
    return await service.ingest(db, req)
