"""Tests for the ticket triage agent.

Covers every path required by .ai/skills/agentic-ai-coding-standard.md §7.
All tests are offline and deterministic — the model is a fake injected router,
never a real provider.
"""

import json
import time

import pytest

from agents.shared.model_router import ModelResponse
from agents.ticket_triage import (
    Category,
    Priority,
    Source,
    TriageConfig,
    classify_ticket,
)
from agents.ticket_triage.tools import (
    MalformedOutputError,
    parse_model_output,
    rule_based_classify,
)


# --- Fake routers (deterministic) -----------------------------------------

class _JsonRouter:
    """Returns a valid JSON classification."""

    def __init__(self, category="Billing", priority="High", reason="ok"):
        self._payload = {"category": category, "priority": priority,
                         "reason": reason}

    def complete(self, prompt, model=None):
        return ModelResponse(model="demo-small", text=json.dumps(self._payload))


class _RaisingRouter:
    def complete(self, prompt, model=None):
        raise RuntimeError("provider exploded")


class _JunkRouter:
    def complete(self, prompt, model=None):
        return ModelResponse(model="demo-small", text="not json at all")


class _OutOfDomainRouter:
    def complete(self, prompt, model=None):
        return ModelResponse(
            model="demo-small",
            text=json.dumps({"category": "Refunds", "priority": "Urgent",
                             "reason": "x"}),
        )


class _HangingRouter:
    def complete(self, prompt, model=None):
        time.sleep(2.0)
        return ModelResponse(model="demo-small", text="{}")


FAST_FALLBACK = TriageConfig(max_retries=0, timeout_seconds=0.2)


# --- Happy path -----------------------------------------------------------

def test_happy_path_uses_model_output():
    result = classify_ticket(
        "I was double charged on my invoice",
        router=_JsonRouter(category="Billing", priority="High",
                           reason="duplicate charge"),
    )
    assert result.category is Category.BILLING
    assert result.priority is Priority.HIGH
    assert result.reason == "duplicate charge"
    assert result.source is Source.MODEL


# --- Bad input ------------------------------------------------------------

def test_bad_input_non_string():
    with pytest.raises(ValueError):
        classify_ticket(123)  # type: ignore[arg-type]


def test_bad_input_too_long():
    with pytest.raises(ValueError):
        classify_ticket("x" * 5000, config=TriageConfig(max_ticket_chars=100))


# --- Empty input ----------------------------------------------------------

def test_empty_input_rejected():
    with pytest.raises(ValueError):
        classify_ticket("   ")


# --- Tool failure (parser handles junk, fails closed) ---------------------

def test_parser_fails_closed_on_junk():
    with pytest.raises(MalformedOutputError):
        parse_model_output("{ not valid")


# --- Model failure -> fallback --------------------------------------------

def test_model_failure_falls_back():
    result = classify_ticket(
        "The app crashes with a 500 error",
        router=_RaisingRouter(), config=FAST_FALLBACK,
    )
    assert result.source is Source.FALLBACK
    assert result.category is Category.TECHNICAL


# --- Malformed model output -> fallback -----------------------------------

def test_malformed_output_falls_back():
    result = classify_ticket(
        "I can't log in, need a password reset",
        router=_JunkRouter(), config=FAST_FALLBACK,
    )
    assert result.source is Source.FALLBACK
    assert result.category is Category.ACCOUNT


# --- Timeout behavior -> fallback -----------------------------------------

def test_timeout_falls_back():
    result = classify_ticket(
        "urgent: refund my subscription now",
        router=_HangingRouter(), config=FAST_FALLBACK,
    )
    assert result.source is Source.FALLBACK
    assert result.category is Category.BILLING
    assert result.priority is Priority.HIGH


# --- Guardrail (out-of-domain label rejected) -----------------------------

def test_guardrail_rejects_out_of_domain():
    result = classify_ticket(
        "question about my invoice",
        router=_OutOfDomainRouter(), config=FAST_FALLBACK,
    )
    # Out-of-domain model labels are rejected; fallback wins.
    assert result.source is Source.FALLBACK
    assert result.category in tuple(Category)
    assert result.priority in tuple(Priority)


# --- Fallback classifier always valid -------------------------------------

def test_rule_based_always_valid():
    result = rule_based_classify("just a general question")
    assert result.category is Category.GENERAL
    assert result.priority is Priority.LOW
    assert result.source is Source.FALLBACK
