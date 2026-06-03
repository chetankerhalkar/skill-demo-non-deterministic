"""Prompt loader.

Keeps prompt text out of business logic. The prompt lives in
``prompts/ticket_triage.md`` and is loaded by reference.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

# repo_root/agents/ticket_triage/prompt.py -> repo_root/prompts/ticket_triage.md
_PROMPT_PATH = (
    Path(__file__).resolve().parents[2] / "prompts" / "ticket_triage.md"
)


@lru_cache(maxsize=1)
def load_prompt_template() -> str:
    """Read the versioned prompt template from disk (cached)."""
    return _PROMPT_PATH.read_text(encoding="utf-8")


def build_prompt(ticket_text: str) -> str:
    """Compose the full prompt for a single ticket."""
    template = load_prompt_template()
    return f"{template}\n\n---\nTICKET:\n{ticket_text}\n"
