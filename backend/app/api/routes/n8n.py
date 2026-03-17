from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import WorkflowRun
from app.schemas.common import IngestRequest
from app.services.classifier import classify_recent_records
from app.services.ingestion import IngestionService
from app.services.radar import run_radar
from app.utils.n8n_client import n8n_client

router = APIRouter()
ingestion_service = IngestionService()


@router.get('/test-connection')
def test_n8n_connection():
    """Test connection to the n8n cloud instance."""
    workflow_info = n8n_client.get_workflow_info()
    if workflow_info:
        return {
            'status': 'connected',
            'workflow_id': n8n_client.workflow_id,
            'workflow_name': workflow_info.get('name', 'Unknown'),
            'base_url': n8n_client.base_url,
        }
    return {
        'status': 'disconnected',
        'workflow_id': n8n_client.workflow_id,
        'base_url': n8n_client.base_url,
        'error': n8n_client.last_error or 'Could not connect to n8n cloud or workflow not found.',
    }


@router.post('/trigger')
async def trigger_n8n_workflow(payload: dict, db: Session = Depends(get_db)):
    """Trigger the configured n8n webhook with custom data."""
    n8n_result = n8n_client.trigger_workflow(payload)
    if n8n_result.get("status") != "failed":
        return {"status": "ok", "mode": "n8n", "result": n8n_result}

    # Fallback path when n8n webhook is not active/unavailable.
    company = payload.get("company", "intel")
    filing_type = payload.get("filing_type", "10-K")
    limit = int(payload.get("limit", 3))
    classify_limit = int(payload.get("classify_limit", 25))

    ingest_result = await ingestion_service.ingest(
        db,
        IngestRequest(
            source_name="sec_edgar",
            source_type="regulatory",
            payload={"company": company, "filing_type": filing_type, "limit": limit},
        ),
    )
    classify_result = await classify_recent_records(db, classify_limit)
    radar_result = await run_radar(db)

    run = WorkflowRun(
        workflow_name="manual-webhook-fallback",
        status="completed",
        trigger_source="backend-fallback",
        metadata_json={
            "n8n_error": n8n_result.get("error"),
            "payload": payload,
            "ingest": ingest_result,
            "classify": classify_result,
            "radar": radar_result,
        },
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    return {
        "status": "ok",
        "mode": "fallback",
        "n8n_error": n8n_result.get("error"),
        "workflow_run_id": str(run.id),
        "ingest": ingest_result,
        "classify": classify_result,
        "radar": radar_result,
    }


@router.post('/webhook/daily-monitoring')
def n8n_daily(payload: dict, db: Session = Depends(get_db)):
    run = WorkflowRun(workflow_name='daily-competitor-monitoring', status='received', trigger_source='n8n', metadata_json=payload)
    db.add(run)
    db.commit()
    return {'status': 'accepted', 'workflow_run_id': str(run.id)}


@router.post('/webhook/weekly-digest')
def n8n_weekly(payload: dict, db: Session = Depends(get_db)):
    run = WorkflowRun(workflow_name='weekly-intelligence-digest', status='received', trigger_source='n8n', metadata_json=payload)
    db.add(run)
    db.commit()
    return {'status': 'accepted', 'workflow_run_id': str(run.id)}


@router.post('/webhook/community-signals')
def n8n_signals(payload: dict, db: Session = Depends(get_db)):
    run = WorkflowRun(workflow_name='community-signals', status='received', trigger_source='n8n', metadata_json=payload)
    db.add(run)
    db.commit()
    return {'status': 'accepted', 'workflow_run_id': str(run.id)}
