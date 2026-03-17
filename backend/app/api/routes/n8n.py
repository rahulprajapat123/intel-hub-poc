from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import WorkflowRun
from app.utils.n8n_client import n8n_client

router = APIRouter()


@router.get("/test-connection")
def test_n8n_connection():
    """Test connection to n8n cloud instance"""
    workflow_info = n8n_client.get_workflow_info()
    if workflow_info:
        return {
            "status": "connected",
            "workflow_id": n8n_client.workflow_id,
            "workflow_name": workflow_info.get("name", "Unknown"),
            "base_url": n8n_client.base_url
        }
    return {
        "status": "disconnected",
        "error": "Could not connect to n8n cloud or workflow not found"
    }


@router.post("/trigger")
def trigger_n8n_workflow(payload: dict):
    """Trigger the n8n cloud workflow with custom data"""
    result = n8n_client.trigger_workflow(payload)
    return result


@router.post("/daily-monitoring")
def n8n_daily(payload: dict, db: Session = Depends(get_db)):
    run = WorkflowRun(workflow_name="daily-competitor-monitoring", status="received", trigger_source="n8n", metadata_json=payload)
    db.add(run)
    db.commit()
    return {"status": "accepted", "workflow_run_id": str(run.id)}


@router.post("/weekly-digest")
def n8n_weekly(payload: dict, db: Session = Depends(get_db)):
    run = WorkflowRun(workflow_name="weekly-intelligence-digest", status="received", trigger_source="n8n", metadata_json=payload)
    db.add(run)
    db.commit()
    return {"status": "accepted", "workflow_run_id": str(run.id)}


@router.post("/community-signals")
def n8n_signals(payload: dict, db: Session = Depends(get_db)):
    run = WorkflowRun(workflow_name="community-signals", status="received", trigger_source="n8n", metadata_json=payload)
    db.add(run)
    db.commit()
    return {"status": "accepted", "workflow_run_id": str(run.id)}
