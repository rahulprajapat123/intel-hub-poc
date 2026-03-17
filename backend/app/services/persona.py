from __future__ import annotations

import re
from collections import Counter

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.adapters.llm.factory import get_llm_client
from app.models.entities import NormalizedRecord, PersonaQuery


STOP_WORDS = {
    "the", "and", "for", "with", "from", "that", "this", "what", "where", "when", "intel", "should",
    "improve", "first", "partner", "program", "experience", "how", "are", "is", "in", "to", "of", "a", "an",
}


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z0-9]+", (text or "").lower())
    return [w for w in words if len(w) > 2 and w not in STOP_WORDS]


def _persona_hints(persona: str) -> dict:
    p = persona.lower()
    if "architect" in p:
        return {"role": "Architect", "partner_type": "Large OEM"}
    if "developer" in p:
        return {"role": "Developer", "partner_type": "ISV"}
    if "marketer" in p:
        return {"role": "Marketing", "partner_type": "SI"}
    if "seller" in p or "sales" in p:
        return {"role": "Sales", "partner_type": "Distributor"}
    if "admin" in p or "operations" in p:
        return {"role": "Admin / Operations", "partner_type": "Large OEM"}
    return {"role": "Product / Business Lead", "partner_type": "Large OEM"}


def _score_record(question_tokens: list[str], record: NormalizedRecord) -> float:
    corpus = " ".join([
        record.title or "",
        record.summary or "",
        record.evidence_text or "",
        record.theme or "",
        record.journey_stage or "",
        record.role or "",
        record.partner_type or "",
    ]).lower()
    counts = Counter(_tokenize(corpus))
    overlap = sum(1 for t in question_tokens if counts.get(t, 0) > 0)
    return (overlap * 0.35) + (record.importance_score * 0.4) + (record.confidence_score * 0.25)


async def ask_persona(db: Session, persona: str, question: str) -> dict:
    hints = _persona_hints(persona)
    q = db.query(NormalizedRecord)
    q = q.filter(NormalizedRecord.role == hints["role"])
    if hints.get("partner_type"):
        q = q.filter(NormalizedRecord.partner_type == hints["partner_type"])

    candidates = q.order_by(desc(NormalizedRecord.captured_at)).limit(60).all()
    if not candidates:
        candidates = db.query(NormalizedRecord).order_by(desc(NormalizedRecord.importance_score), desc(NormalizedRecord.captured_at)).limit(60).all()

    question_tokens = _tokenize(question)
    ranked = sorted(candidates, key=lambda r: _score_record(question_tokens, r), reverse=True)
    evidence_rows = ranked[:8]

    evidence_pack = []
    for e in evidence_rows:
        evidence_pack.append(
            {
                "evidence_id": str(e.id),
                "source": e.source_name,
                "source_url": e.source_url,
                "competitor": e.competitor,
                "role": e.role,
                "partner_type": e.partner_type,
                "journey_stage": e.journey_stage,
                "theme": e.theme,
                "importance_score": e.importance_score,
                "evidence": (e.evidence_text or "")[:500],
            }
        )

    client = get_llm_client()
    llm_out = await client.persona_answer(
        persona=persona,
        question=question,
        evidence="\n".join([f"[{x['evidence_id']}] {x['evidence']}" for x in evidence_pack]),
    )

    answer = llm_out.get("persona_answer", "No answer generated.")
    citations = llm_out.get("citations", [])
    if not citations:
        citations = [x["evidence_id"] for x in evidence_pack[:3]]

    query = PersonaQuery(
        persona=persona,
        question=question,
        answer=answer,
        evidence_ids=citations,
    )
    db.add(query)
    db.commit()

    return {
        "persona": persona,
        "question": question,
        "answer": answer,
        "ideal_state_needs": llm_out.get("ideal_state_needs", []),
        "intel_implications": llm_out.get("intel_implications", []),
        "citations": citations,
        "evidence": evidence_pack,
    }
