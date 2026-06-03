"""Tool logic for ticket triage — separate from agent orchestration.

Two single-purpose tools:
- ``parse_model_output``: validate + constrain untrusted model output.
- ``rule_based_classify``: deterministic offline fallback classifier.
"""

from __future__ import annotations

import json

from agents.ticket_triage.state import (
    Category,
    Priority,
    Source,
    TicketClassification,
)


class MalformedOutputError(ValueError):
    """Raised when model output cannot be parsed or is out-of-domain."""


# --- Output tool: parse + guardrail ---------------------------------------

def parse_model_output(raw: str) -> TicketClassification:
    """Parse untrusted model output into a typed result.

    Fails closed: anything unparseable or out-of-domain raises
    ``MalformedOutputError`` so the caller can fall back.
    """
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, TypeError) as exc:
        raise MalformedOutputError(f"output not valid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise MalformedOutputError("output JSON is not an object")

    try:
        category = Category(str(data.get("category")))
        priority = Priority(str(data.get("priority")))
    except ValueError as exc:
        raise MalformedOutputError(f"out-of-domain label: {exc}") from exc

    reason = str(data.get("reason", "")).strip()
    if not reason:
        raise MalformedOutputError("missing reason")

    return TicketClassification(
        category=category, priority=priority, reason=reason, source=Source.MODEL
    )


# --- Fallback tool: deterministic rules -----------------------------------

_CATEGORY_KEYWORDS: dict[Category, tuple[str, ...]] = {
    Category.BILLING: (
        "invoice", "payment", "charge", "charged", "refund", "billing",
        "subscription", "credit card", "price", "receipt",
    ),
    Category.TECHNICAL: (
        "error", "bug", "crash", "broken", "not working", "fail", "failed",
        "exception", "500", "timeout", "outage", "down",
    ),
    Category.ACCOUNT: (
        "login", "log in", "password", "reset", "locked", "account",
        "sign in", "email change", "username", "2fa",
    ),
}

_HIGH_PRIORITY = (
    "urgent", "asap", "immediately", "outage", "down", "critical",
    "cannot access", "can't access", "security", "breach", "data loss",
)
_MEDIUM_PRIORITY = (
    "error", "bug", "failed", "refund", "charged twice", "locked", "broken",
)


def _classify_category(text: str) -> Category:
    scores = {
        cat: sum(1 for kw in kws if kw in text)
        for cat, kws in _CATEGORY_KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else Category.GENERAL


def _classify_priority(text: str) -> Priority:
    if any(kw in text for kw in _HIGH_PRIORITY):
        return Priority.HIGH
    if any(kw in text for kw in _MEDIUM_PRIORITY):
        return Priority.MEDIUM
    return Priority.LOW


def rule_based_classify(ticket_text: str) -> TicketClassification:
    """Deterministic keyword fallback. Always returns a valid result."""
    text = ticket_text.lower()
    category = _classify_category(text)
    priority = _classify_priority(text)
    reason = (
        f"Matched {category.value} keywords; priority {priority.value} "
        f"from urgency cues (rule-based fallback)."
    )
    return TicketClassification(
        category=category, priority=priority, reason=reason,
        source=Source.FALLBACK,
    )
