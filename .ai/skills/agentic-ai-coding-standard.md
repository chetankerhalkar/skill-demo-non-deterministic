# Agentic AI Coding Standard

> Read this skill **before** generating any agentic AI code in this repository.
> It is binding guidance: produce code that is safe, modular, observable, and
> testable. When a rule here conflicts with convenience, follow the rule.

## 1. Purpose

This standard guides AI coding tools to generate agentic code (agents, graph
nodes, tool functions, routers) that is:

- **Safe** — validated inputs/outputs, bounded execution, no leaked secrets.
- **Modular** — small units with one responsibility, easy to test and reuse.
- **Observable** — important steps emit safe trace logs.
- **Testable** — every path (success and failure) can be exercised in isolation,
  offline, and deterministically.

Apply it to new code and to any edits that touch agent control flow, model
calls, prompts, tools, or state.

## 2. Architecture Rules

- Keep **agent logic, tool logic, prompts, validation, and state separate**. Do
  not mix prompt text, business rules, and model calls in one function.
- **Use existing framework patterns from the repository.** Match the structure,
  base classes, and helpers already present (e.g. `agents/shared/`). Do not
  introduce a parallel pattern.
- Keep **graph nodes, agent steps, and tool functions small** — one clear
  responsibility each. Prefer composing small units over one large function.
- Use **typed state models** where possible (dataclasses, `TypedDict`,
  Pydantic, `Enum`/`Literal` for closed sets). State crossing a node/step
  boundary should be a typed object, not a loose dict.

## 3. Model Rules

- **Do not create direct model calls if a router or approved client exists.**
  Route through the **approved model router or approved model client**
  (e.g. `ApprovedModelRouter`).
- **Do not hardcode model names, temperature, token limits, or vendor
  settings.** Pass them via configuration or the router's approved defaults.
- Treat model output as **untrusted**: validate and constrain it (see §5).

## 4. Prompt Rules

- **Keep prompts outside business logic.** No inline prompt strings in agent or
  tool code.
- **Store prompts in prompt files or approved prompt modules** (e.g. the
  `prompts/` directory). Load them by reference.
- Version prompts as plain, reviewable artifacts. A prompt change must be
  diffable independently of code.
- Never embed secrets, credentials, or customer data in a prompt.

## 5. Tool Rules

- **Validate tool input and output.** Reject malformed input before acting;
  verify output shape/values before returning them upstream.
- Constrain results to the expected domain (e.g. category must be within the
  approved set). Fail closed on out-of-domain values.
- Keep each tool function single-purpose and side-effect-explicit.

## 6. Safety and Observability Rules

- **Add timeout handling and retry limits** to every external/model/tool call.
  No unbounded waits; cap retries with backoff.
- **Avoid infinite loops.** Bound every agent loop with a max-iteration / max-
  step limit and a clear termination condition.
- **Add safe trace logs for important agent steps** (decisions, tool calls,
  routing, fallbacks) so runs are reconstructable.
- **Avoid logging secrets or sensitive data.** Redact keys, tokens, credentials,
  and PII before logging.
- Provide a defined **fallback path** when a model or tool fails — degrade
  gracefully rather than crashing the whole run.

## 7. Testing Rules

Add tests covering **all** of these paths:

- **Happy path** — valid input produces expected output.
- **Bad input** — malformed/invalid input is rejected.
- **Empty input** — empty/whitespace input is handled safely.
- **Tool failure** — a failing tool is handled, not propagated blindly.
- **Model fallback** — when the model errors, the fallback path runs.
- **Timeout behavior** — slow/hanging calls are bounded and handled.
- **Malformed model output** — invalid/unparseable output is caught and handled.
- **Guardrail behavior** — out-of-domain or unsafe results are blocked.

Tests must run **offline and deterministically** — use the fake/approved router,
never a real provider.

## 8. Final Output Rules

After generating or changing code, report:

- **Changed files** — what was added or modified.
- **Architecture impact** — how structure/flow changed.
- **Prompt changes** — new or edited prompt files/modules.
- **Tool changes** — new or modified tools and their contracts.
- **Tests** — what paths are now covered (map to §7).
- **Risks** — known gaps, brittle spots, assumptions a reviewer must check.
- **Manual validation steps** — how to verify behavior by hand.
- **Config changes** — new settings, env vars, or defaults introduced.
