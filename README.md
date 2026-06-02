# Agentic AI Coding Demo

A small, clean demo repository used to showcase **agentic AI coding skill
files**. It is intentionally lightweight: everything here is a placeholder.

> ⚠️ This is a demo. There are **no real API keys** and **no real model
> provider calls**. The model router returns deterministic stub responses.

## Layout

```
agents/
  shared/          # reusable helpers (model router, logging, validators)
  ticket_triage/   # example agent (placeholder)
prompts/           # versionable prompt files, outside business logic
tests/             # happy-path and failure-path tests
.ai/skills/        # agentic AI skill files
```

## Quick start

```bash
pip install -e ".[dev]"
pytest
```

The fake `ApprovedModelRouter` keeps tests fast, offline, and deterministic.
