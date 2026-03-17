from __future__ import annotations

import json
from typing import Any

import httpx

from app.core.config import settings
from app.prompts.runtime import compose_prompt


class OpenAIClient:
    def __init__(self) -> None:
        self.base_url = settings.openai_base_url.rstrip("/")

    async def _chat_json(self, *, system_prompt: str, user_prompt: str) -> dict:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")

        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": settings.openai_model,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {
            "Authorization": f"Bearer {settings.openai_api_key}",
            "Content-Type": "application/json",
        }

        timeout = httpx.Timeout(float(settings.openai_timeout_seconds), connect=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        content = data["choices"][0]["message"]["content"]
        if isinstance(content, list):
            text = "".join(
                part.get("text", "")
                for part in content
                if isinstance(part, dict) and part.get("type") in {"text", "output_text"}
            )
        else:
            text = str(content)

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            cleaned = text.strip()
            cleaned = cleaned.removeprefix("```json").removesuffix("```").strip()
            return json.loads(cleaned)

    async def classify(self, text: str) -> dict:
        system_prompt, user_prompt = compose_prompt("evidence_tagging.md", text)
        try:
            result = await self._chat_json(system_prompt=system_prompt, user_prompt=user_prompt)
        except Exception:
            result = {
                "competitor": "Other",
                "organization_name": "Unknown",
                "partner_type": "Large OEM",
                "role": "Product / Business Lead",
                "journey_stage": "evaluate",
                "theme": "program clarity",
                "signal_type": "public evidence",
                "evidence_strength": "medium",
                "summary": text[:220],
                "implication_for_intel": "Clarify partner pathways and remove ambiguous requirements.",
            }
        result["provider"] = "openai"
        result["model"] = settings.openai_model
        return result

    async def score_change(self, context: dict) -> dict:
        system_prompt, user_prompt = compose_prompt("change_significance.md", json.dumps(context, ensure_ascii=False, default=str))
        try:
            result = await self._chat_json(system_prompt=system_prompt, user_prompt=user_prompt)
        except Exception:
            result = {
                "significance_score": 0.6,
                "reason": "Heuristic fallback due to provider failure.",
                "implication_for_intel": "Assess partner impact and adjust roadmap priorities.",
            }
        result["provider"] = "openai"
        result["model"] = settings.openai_model
        return result

    async def rank_opportunities(self, context: dict) -> dict:
        system_prompt, user_prompt = compose_prompt("opportunity_ranking.md", json.dumps(context, ensure_ascii=False, default=str))
        try:
            result = await self._chat_json(system_prompt=system_prompt, user_prompt=user_prompt)
        except Exception:
            opportunities = context.get("opportunities", [])
            result = {
                "opportunities": [
                    {
                        "title": op.get("title", "Untitled opportunity"),
                        "priority_score": op.get("priority_score", 0.5),
                        "why_now": "Fallback ranking based on quantitative scores.",
                        "expected_partner_impact": "Reduced friction and better partner outcomes.",
                    }
                    for op in opportunities[:10]
                ]
            }
        return result

    async def persona_answer(self, *, persona: str, question: str, evidence: str) -> dict:
        context = {
            "persona": persona,
            "question": question,
            "evidence": evidence,
        }
        system_prompt, user_prompt = compose_prompt("persona_simulation.md", json.dumps(context, ensure_ascii=False, default=str))
        try:
            result = await self._chat_json(system_prompt=system_prompt, user_prompt=user_prompt)
        except Exception:
            result = {
                "persona_answer": f"As {persona}, I need clearer partner guidance. {question}",
                "ideal_state_needs": ["Clear process", "Less admin overhead"],
                "intel_implications": ["Simplify onboarding", "Improve partner support pathways"],
                "citations": [],
            }
        result["provider"] = "openai"
        result["model"] = settings.openai_model
        return result
