"""Simple validation helpers for agent inputs."""

from __future__ import annotations


def is_non_empty(value: str) -> bool:
    """True if value is a string with non-whitespace content."""
    return isinstance(value, str) and bool(value.strip())


def require_non_empty(value: str, field: str = "value") -> str:
    """Return value if non-empty, else raise ValueError."""
    if not is_non_empty(value):
        raise ValueError(f"{field} must be a non-empty string")
    return value


def in_range(number: float, low: float, high: float) -> bool:
    """True if low <= number <= high."""
    return low <= number <= high
