"""Ticket triage agent — orchestration only.

Flow:
    validate input
      -> load prompt (from file)
      -> resilient model call via approved router (timeout + bounded retries)
      -> parse + guardrail model output
      -> on any failure, deterministic rule-based fallback
      -> safe trace log
      -> typed result

No direct provider calls; the approved ``ApprovedModelRouter`` is injected.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from dataclasses import dataclass, field

from agents.shared.logging import safe_log
from agents.shared.model_router import ApprovedModelRouter
from agents.shared.validators import require_non_empty
from agents.ticket_triage.config import TriageConfig
from agents.ticket_triage.prompt import build_prompt
from agents.ticket_triage.state import TicketClassification, TicketInput
from agents.ticket_triage.tools import (
    MalformedOutputError,
    parse_model_output,
    rule_based_classify,
)


def validate_input(ticket: str, config: TriageConfig) -> TicketInput:
    """Reject empty, non-string, or over-long input. Fail closed."""
    if not isinstance(ticket, str):
        raise ValueError("ticket must be a string")
    require_non_empty(ticket, field="ticket")
    if len(ticket) > config.max_ticket_chars:
        raise ValueError(
            f"ticket exceeds {config.max_ticket_chars} chars"
        )
    return TicketInput(text=ticket)


@dataclass
class TicketTriageAgent:
    """Classifies support tickets by category, priority, and reason."""

    router: ApprovedModelRouter = field(default_factory=ApprovedModelRouter)
    config: TriageConfig = field(default_factory=TriageConfig)

    def _resilient_complete(self, prompt: str) -> str:
        """Call the router with a per-attempt timeout and bounded retries.

        Returns the raw model text. Raises the last error if every attempt
        fails — the caller is responsible for falling back.
        """
        last_error: Exception | None = None
        attempts = self.config.max_retries + 1  # bounded: no infinite loop
        for attempt in range(1, attempts + 1):
            # New executor per attempt; shutdown(wait=False) so a hung worker
            # never blocks the timeout (a `with` block would join it).
            pool = ThreadPoolExecutor(max_workers=1)
            future = pool.submit(
                self.router.complete, prompt, self.config.model
            )
            try:
                response = future.result(timeout=self.config.timeout_seconds)
                return response.text
            except FuturesTimeout as exc:
                last_error = exc
                future.cancel()
                safe_log(f"model timeout on attempt {attempt}/{attempts}",
                         level="WARNING")
            except Exception as exc:  # noqa: BLE001 - router may raise anything
                last_error = exc
                safe_log(f"model error on attempt {attempt}/{attempts}: {exc}",
                         level="WARNING")
            finally:
                pool.shutdown(wait=False)
        assert last_error is not None
        raise last_error

    def classify(self, ticket: str) -> TicketClassification:
        ticket_input = validate_input(ticket, self.config)
        prompt = build_prompt(ticket_input.text)

        try:
            raw = self._resilient_complete(prompt)
            result = parse_model_output(raw)  # guardrail: validate output
            safe_log(
                f"triaged via model -> {result.category.value}/"
                f"{result.priority.value}"
            )
            return result
        except (MalformedOutputError, Exception) as exc:  # noqa: BLE001
            safe_log(f"falling back to rules: {exc}", level="WARNING")
            result = rule_based_classify(ticket_input.text)
            safe_log(
                f"triaged via fallback -> {result.category.value}/"
                f"{result.priority.value}"
            )
            return result


def classify_ticket(
    ticket: str,
    router: ApprovedModelRouter | None = None,
    config: TriageConfig | None = None,
) -> TicketClassification:
    """Convenience wrapper for a one-off classification."""
    agent = TicketTriageAgent(
        router=router or ApprovedModelRouter(),
        config=config or TriageConfig(),
    )
    return agent.classify(ticket)
