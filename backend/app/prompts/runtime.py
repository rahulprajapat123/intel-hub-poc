from __future__ import annotations

from pathlib import Path

PROMPT_DIR = Path(__file__).resolve().parent


def load_prompt(name: str) -> str:
    path = PROMPT_DIR / name
    return path.read_text(encoding="utf-8").strip()


def compose_prompt(template_name: str, context: str) -> tuple[str, str]:
    system = load_prompt(template_name)
    user = f"Context:\n{context}\n\nReturn only valid JSON that matches the schema."
    return system, user
