from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    source_name: str = ""
    source_type: str
    source_url: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class NormalizeRequest(BaseModel):
    raw_source_id: str | None = None
    raw_snapshot_path: str | None = None
    source_name: str
    source_type: str
    source_url: str | None = None
    evidence_text: str
    title: str | None = None
    competitor: str | None = None
    organization_name: str | None = None
    partner_type: str | None = None
    role: str | None = None
    journey_stage: str | None = None
    theme: str | None = None
    signal_type: str | None = None
    evidence_strength: str | None = None
    summary: str | None = None
    tags: list[str] = Field(default_factory=list)
    implication_for_intel: str | None = None


class PersonaAskRequest(BaseModel):
    persona: str
    question: str
    filters: dict[str, Any] = Field(default_factory=dict)


class BasicResponse(BaseModel):
    status: str
    detail: str | None = None


class RecordOut(BaseModel):
    id: str
    competitor: str
    role: str | None
    partner_type: str | None
    journey_stage: str | None
    theme: str | None
    signal_type: str | None
    importance_score: float
    confidence_score: float
    evidence_text: str
    source_url: str | None
    captured_at: datetime

    class Config:
        from_attributes = True
