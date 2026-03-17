from __future__ import annotations

from datetime import datetime, timezone
from difflib import SequenceMatcher

from app.adapters.llm.factory import get_llm_client
from app.services.scoring import evidence_weight, role_criticality


def _recency_score(captured_at: datetime) -> float:
    now = datetime.now(timezone.utc)
    point = captured_at if captured_at.tzinfo else captured_at.replace(tzinfo=timezone.utc)
    days = max((now - point).days, 0)
    return max(0.1, 1 - (days / 60))


def heuristic_change_significance(*, old_text: str, new_text: str, evidence_strength: str, role: str | None, corroboration: int, captured_at: datetime) -> float:
    similarity = SequenceMatcher(None, old_text or "", new_text or "").ratio()
    delta = 1 - similarity
    score = (
        delta * 0.4
        + evidence_weight(evidence_strength) * 0.2
        + role_criticality(role) * 0.2
        + min(corroboration / 5, 1.0) * 0.1
        + _recency_score(captured_at) * 0.1
    )
    return round(min(max(score, 0.0), 1.0), 3)


async def score_change_significance(context: dict) -> dict:
    heuristic = heuristic_change_significance(
        old_text=context.get("previous_evidence_text", ""),
        new_text=context.get("current_evidence_text", ""),
        evidence_strength=context.get("evidence_strength", "medium"),
        role=context.get("role"),
        corroboration=int(context.get("corroboration", 1)),
        captured_at=context.get("captured_at"),
    )

    client = get_llm_client()
    llm_out = await client.score_change(context)
    llm_score = float(llm_out.get("significance_score", heuristic))

    blended = round((heuristic * 0.55) + (llm_score * 0.45), 3)
    return {
        "significance_score": blended,
        "heuristic_score": heuristic,
        "llm_score": llm_score,
        "reason": llm_out.get("reason", "Heuristic-only significance score."),
        "implication_for_intel": llm_out.get("implication_for_intel", "Monitor for partner-impacting shifts."),
    }
