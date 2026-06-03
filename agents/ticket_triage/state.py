"""Typed state models for ticket triage.

Closed sets are modelled as Enums so out-of-domain values cannot be
represented. State that crosses a step boundary is a typed object.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Category(str, Enum):
    BILLING = "Billing"
    TECHNICAL = "Technical"
    ACCOUNT = "Account"
    GENERAL = "General"


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Source(str, Enum):
    """Where the classification came from — for observability."""

    MODEL = "model"
    FALLBACK = "fallback"


@dataclass(frozen=True)
class TicketInput:
    """Validated raw ticket text."""

    text: str


@dataclass(frozen=True)
class TicketClassification:
    """Result of triaging one ticket."""

    category: Category
    priority: Priority
    reason: str
    source: Source
