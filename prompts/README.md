# Prompts

Prompts live here, **outside** of business logic.

## Why

- **Versionable** — prompts change often; keeping them as plain files lets you
  diff, review, and roll back changes in git like any other artifact.
- **Separation of concerns** — agent code stays stable while prompt wording is
  tuned independently. No code change is needed to iterate on a prompt.
- **Reviewable** — non-engineers can read and suggest edits without touching
  Python.

## Convention

- One prompt per file, named by purpose (e.g. `ticket_triage.md`).
- Add a version suffix or header when behavior changes meaningfully.
- Never embed secrets or API keys in a prompt file.
