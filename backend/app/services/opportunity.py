from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.adapters.llm.factory import get_llm_client
from app.models.entities import NormalizedRecord
from app.services.scoring import evidence_weight, role_criticality


def _recency_factor(captured_at: datetime) -> float:
    now = datetime.now(timezone.utc)
    point = captured_at if captured_at.tzinfo else captured_at.replace(tzinfo=timezone.utc)
    days = max((now - point).days, 0)
    return max(0.1, 1 - (days / 90))


def opportunity_priority(*, frequency: int, recency: float, evidence_strength: str, corroboration: int, role: str | None, competitor_advantage: float, partner_relevance: float) -> float:
    score = (
        min(frequency / 10, 1.0) * 0.25
        + recency * 0.15
        + evidence_weight(evidence_strength) * 0.15
        + min(corroboration / 6, 1.0) * 0.15
        + role_criticality(role) * 0.1
        + competitor_advantage * 0.1
        + partner_relevance * 0.1
    )
    return round(min(max(score, 0.0), 1.0), 3)


async def rank_opportunities(db: Session, limit: int = 10) -> dict:
    groups = (
        db.query(
            NormalizedRecord.theme,
            NormalizedRecord.journey_stage,
            NormalizedRecord.role,
            func.count(NormalizedRecord.id).label("freq"),
            func.max(NormalizedRecord.captured_at).label("latest"),
            func.avg(NormalizedRecord.importance_score).label("avg_importance"),
            func.avg(NormalizedRecord.confidence_score).label("avg_confidence"),
            func.min(NormalizedRecord.evidence_strength).label("evidence_strength"),
        )
        .group_by(NormalizedRecord.theme, NormalizedRecord.journey_stage, NormalizedRecord.role)
        .order_by(desc(func.count(NormalizedRecord.id)))
        .limit(100)
        .all()
    )

    opportunities = []
    for g in groups:
        competitor_advantage = min(float(g.avg_importance or 0), 1.0)
        partner_relevance = min(float(g.avg_confidence or 0), 1.0)
        recency = _recency_factor(g.latest)
        priority = opportunity_priority(
            frequency=int(g.freq),
            recency=recency,
            evidence_strength=(g.evidence_strength or "medium"),
            corroboration=max(1, int(g.freq / 2)),
            role=g.role,
            competitor_advantage=competitor_advantage,
            partner_relevance=partner_relevance,
        )
        opportunities.append(
            {
                "title": f"Improve {g.theme or 'experience'} during {g.journey_stage or 'journey'}",
                "theme": g.theme,
                "journey_stage": g.journey_stage,
                "role": g.role,
                "frequency": int(g.freq),
                "priority_score": priority,
                "why_now": "Repeated cross-source friction signals",
                "expected_partner_impact": "Higher conversion and lower operational burden",
            }
        )

    opportunities = sorted(opportunities, key=lambda o: o["priority_score"], reverse=True)

    client = get_llm_client()
    ranked = await client.rank_opportunities({"opportunities": opportunities[: max(limit * 2, 10)]})
    llm_ranked = ranked.get("opportunities", [])

    merged = []
    for idx, op in enumerate(opportunities[:limit]):
        llm_op = llm_ranked[idx] if idx < len(llm_ranked) else {}
        merged.append(
            {
                **op,
                "title": llm_op.get("title", op["title"]),
                "priority_score": float(llm_op.get("priority_score", op["priority_score"])),
                "why_now": llm_op.get("why_now", op["why_now"]),
                "expected_partner_impact": llm_op.get("expected_partner_impact", op["expected_partner_impact"]),
            }
        )

    return {"opportunities": sorted(merged, key=lambda o: o["priority_score"], reverse=True)}
