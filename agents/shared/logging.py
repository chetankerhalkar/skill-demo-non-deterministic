"""Minimal, safe logging helper for the demo.

`safe_log` redacts obvious secrets so demo output never leaks keys.
"""

from __future__ import annotations

import re

_SECRET_PATTERN = re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[=:]\s*\S+")


def redact(message: str) -> str:
    """Mask anything that looks like a secret."""
    return _SECRET_PATTERN.sub(r"\1=***", message)


def safe_log(message: str, level: str = "INFO") -> str:
    """Print and return a redacted, level-prefixed log line."""
    line = f"[{level.upper()}] {redact(str(message))}"
    print(line)
    return line
