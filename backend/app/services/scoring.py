from datetime import datetime, timezone


def _recency_factor(captured_at: datetime) -> float:
    now = datetime.now(timezone.utc)
    point = captured_at if captured_at.tzinfo else captured_at.replace(tzinfo=timezone.utc)
    days = max((now - point).days, 0)
    return max(0.1, 1 - (days / 90))


def evidence_weight(level: str) -> float:
    return {"high": 1.0, "medium": 0.7, "weak": 0.4}.get(level, 0.5)


def role_criticality(role: str | None) -> float:
    return {
        "Executive": 1.0,
        "Product / Business Lead": 0.9,
        "Architect": 0.85,
        "Developer": 0.8,
        "Sales": 0.75,
        "Marketing": 0.7,
        "Admin / Operations": 0.8,
    }.get(role or "", 0.6)


def score_importance(*, frequency: int, corroborating_sources: int, evidence_strength_level: str, captured_at: datetime, role: str | None) -> float:
    base = frequency * 0.25 + corroborating_sources * 0.2
    score = (base + evidence_weight(evidence_strength_level) * 0.35 + role_criticality(role) * 0.2) * _recency_factor(captured_at)
    return round(min(score, 1.0), 3)


def score_confidence(*, corroborating_sources: int, evidence_strength_level: str) -> float:
    score = (corroborating_sources / 5) * 0.5 + evidence_weight(evidence_strength_level) * 0.5
    return round(min(score, 1.0), 3)
