# Tests

Tests cover both the **happy path** and **failure paths**.

## Happy path

Verify the expected behavior when inputs are valid — e.g. an approved model
returns a deterministic stub response, and validators accept good input.

## Failure paths

Verify the system fails safely when things go wrong:

- An unapproved model raises `ValueError`.
- Empty or malformed input is rejected by validators.
- Secrets are redacted by `safe_log`.

## Running

```bash
pytest
```

Tests use the fake `ApprovedModelRouter`, so they never call a real provider
and stay fast and deterministic.
