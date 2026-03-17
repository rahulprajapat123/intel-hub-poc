class MockLLMClient:
    async def classify(self, text: str) -> dict:
        return {
            "competitor": "Other",
            "organization_name": "Unknown",
            "role": "Product / Business Lead",
            "partner_type": "Large OEM",
            "journey_stage": "evaluate",
            "theme": "program clarity",
            "signal_type": "public evidence",
            "evidence_strength": "medium",
            "summary": text[:220],
            "implication_for_intel": "Clarify pathways and reduce process ambiguity.",
        }

    async def score_change(self, context: dict) -> dict:
        return {
            "significance_score": 0.62,
            "reason": "Detected meaningful content delta in partner-facing messaging and journey touchpoints.",
            "implication_for_intel": "Monitor and respond with clearer differentiation in enablement pathways.",
        }

    async def rank_opportunities(self, context: dict) -> dict:
        opportunities = context.get("opportunities", [])
        ranked = []
        for idx, op in enumerate(opportunities[:10]):
            ranked.append(
                {
                    "title": op.get("title", f"Opportunity {idx + 1}"),
                    "priority_score": min(1.0, 0.8 - (idx * 0.05)),
                    "why_now": "Recurring friction and recent corroborated signals.",
                    "expected_partner_impact": "Reduced onboarding and operational friction.",
                }
            )
        return {"opportunities": ranked}

    async def persona_answer(self, *, persona: str, question: str, evidence: str) -> dict:
        return {
            "persona_answer": (
                f"As {persona}, I need fewer handoffs and clearer enablement paths. "
                f"Intel should prioritize onboarding clarity, technical enablement, and lower admin burden. "
                f"Question addressed: {question}"
            ),
            "ideal_state_needs": [
                "Unified portal navigation",
                "Role-specific enablement paths",
                "Lower admin burden for incentives",
            ],
            "intel_implications": [
                "Streamline onboarding",
                "Improve contextual content relevance",
            ],
            "citations": [],
        }
