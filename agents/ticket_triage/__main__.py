"""CLI demo: classify a ticket passed on the command line.

Usage:
    python -m agents.ticket_triage "I was charged twice this month"
"""

from __future__ import annotations

import sys

from agents.ticket_triage import classify_ticket


def main(argv: list[str]) -> int:
    ticket = " ".join(argv).strip()
    if not ticket:
        print('Usage: python -m agents.ticket_triage "<ticket text>"')
        return 1
    result = classify_ticket(ticket)
    print(f"Category: {result.category.value}")
    print(f"Priority: {result.priority.value}")
    print(f"Reason:   {result.reason}")
    print(f"Source:   {result.source.value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
