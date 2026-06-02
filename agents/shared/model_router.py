"""Fake, deterministic model router for demos and tests.

This module intentionally does NOT call any real model provider. It returns
stable placeholder responses so tests stay fast and reproducible.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Models that are "approved" for this demo. Anything else is rejected.
APPROVED_MODELS = ("demo-small", "demo-large")


@dataclass
class ModelResponse:
    """A deterministic placeholder response."""

    model: str
    text: str
    tokens: int = 0


@dataclass
class ApprovedModelRouter:
    """Routes prompts to an approved model and returns a fake response.

    No network calls are made. The output is derived only from the input,
    so the same prompt always yields the same response.
    """

    default_model: str = "demo-small"
    approved: tuple[str, ...] = field(default=APPROVED_MODELS)

    def is_approved(self, model: str) -> bool:
        return model in self.approved

    def complete(self, prompt: str, model: str | None = None) -> ModelResponse:
        chosen = model or self.default_model
        if not self.is_approved(chosen):
            raise ValueError(f"Model not approved: {chosen!r}")
        text = f"[{chosen}] stub response for: {prompt.strip()[:80]}"
        return ModelResponse(model=chosen, text=text, tokens=len(prompt.split()))


def route(prompt: str, model: str | None = None) -> ModelResponse:
    """Convenience wrapper around :class:`ApprovedModelRouter`."""
    return ApprovedModelRouter().complete(prompt, model=model)
