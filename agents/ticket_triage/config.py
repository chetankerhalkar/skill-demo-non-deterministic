"""Configuration for the ticket triage agent.

No vendor settings are hardcoded here. ``model`` defaults to ``None`` so the
approved router's own default model is used.
"""

from __future__ import annotations

from dataclasses import dataclass

# Input guardrail: reject absurdly long tickets (likely malformed / abusive).
MAX_TICKET_CHARS = 4000


@dataclass(frozen=True)
class TriageConfig:
    """Tunable, non-vendor settings for one triage run."""

    max_retries: int = 2          # total attempts = max_retries + 1
    timeout_seconds: float = 5.0  # per-attempt bound on the model call
    model: str | None = None      # None -> approved router default
    max_ticket_chars: int = MAX_TICKET_CHARS
