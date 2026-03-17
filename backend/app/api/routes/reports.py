from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import Report
from app.services.opportunity import rank_opportunities
from app.services.reporting import generate_benchmark_report

router = APIRouter()


@router.get("/benchmark")
def report_benchmark(db: Session = Depends(get_db)):
    report = generate_benchmark_report(db)
    return {"id": str(report.id), "title": report.title, "created_at": report.created_at}


@router.get("/latest/markdown", response_class=PlainTextResponse)
def report_latest_markdown(db: Session = Depends(get_db)):
    report = db.query(Report).order_by(desc(Report.created_at)).first()
    return report.content_markdown if report else "No report available."


@router.get("/latest/csv", response_class=PlainTextResponse)
def report_latest_csv(db: Session = Depends(get_db)):
    report = db.query(Report).order_by(desc(Report.created_at)).first()
    return report.content_csv if report and report.content_csv else "No CSV report available."


@router.get("/opportunities")
async def report_opportunities(limit: int = 10, db: Session = Depends(get_db)):
    return await rank_opportunities(db, limit=limit)
