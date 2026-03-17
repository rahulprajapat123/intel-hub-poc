from app.core.config import settings


class AnthropicClient:
    async def classify(self, text: str) -> dict:
        # TODO: implement live Anthropic call.
        return {
            "competitor": "Other",
            "organization_name": "Unknown",
            "theme": "program clarity",
            "signal_type": "public evidence",
            "evidence_strength": "medium",
            "summary": text[:220],
            "provider": "anthropic",
            "model": settings.anthropic_model,
        }

    async def score_change(self, context: dict) -> dict:
        # TODO: replace with live Anthropic call.
        return {
            "significance_score": 0.6,
            "reason": f"[anthropic:{settings.anthropic_model}] Placeholder change significance reasoning.",
            "implication_for_intel": "Assess impact and update partner experience priorities.",
        }

    async def rank_opportunities(self, context: dict) -> dict:
        # TODO: replace with live Anthropic call.
        return {
            "opportunities": [
                {
                    "title": "[placeholder] Improve onboarding guidance",
                    "priority_score": 0.78,
                    "why_now": "Corroborated cross-source friction patterns.",
                    "expected_partner_impact": "Lower onboarding failure and support burden.",
                }
            ]
        }

    async def persona_answer(self, *, persona: str, question: str, evidence: str) -> dict:
        # TODO: replace with live Anthropic call.
        return {
            "persona_answer": f"[anthropic:{settings.anthropic_model}] Persona={persona}. Grounded response placeholder for: {question}",
            "ideal_state_needs": ["Clearer enablement", "Lower friction"],
            "intel_implications": ["Reduce admin burden", "Improve support transparency"],
            "citations": [],
        }
