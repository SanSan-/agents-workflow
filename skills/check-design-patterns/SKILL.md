---
name: check-design-patterns
description: Design or review software boundaries, contracts, patterns, ownership, failure handling and staged refactoring. Audit code against project rules and track verified findings. Skip purely local algorithm edits and patterns in raw data.
---

# Design and review software boundaries

When using this skill directly, check `~/.agents-workflow/preferences.md` if present. Apply only the rules for the current task and project.

Use this before choosing a design, changing responsibility or recommending a refactoring, including short chat answers. A component that starts owning cleanup, retries, state, data access or an external effect changes the design even if its method signatures stay the same. Follow the requested scope and language. A request for analysis alone authorizes no file edits.

## Read the relevant guidance first

Identify each distinct design decision. **Search the [catalog](catalog.md) and read each applicable article in full before deciding.** Use short English phrases even for requests in other languages. Use the table below to select precise query terms. A general review article cannot substitute for a technical one. Check the descriptions and read only relevant results.

| Situation | Search terms |
|---|---|
| Shared rules, reasons to change, redundant middle layer | `share business rules`, `remove abstraction` |
| New public capability, substitutability, module dependency | `public API`, `dependency direction` |
| Selectable formula, workflow history, external translation | `strategy`, `state machine`, `translate errors` |
| Creating clients, wrapper ordering and counting | `resource lifecycle`, `wrapper order` |
| Subscribers, job cancellation, database and broker | `subscriber lag`, `dispatcher worker`, `transactional outbox` |
| Lost reply, concurrent redelivery, restart with unfinished external work | `retry timeout`, `retry owner`, `competing claims` |
| Projection and hidden database calls, replacing a live implementation | `query ownership`, `safe rollout` |
| File or package audit, updating a plan, executable architecture rules | `per file audit`, `repeated audit`, `build rule` |

Use Python 3.9+ from this directory. On Windows a working launcher can run `py -3 -B -X utf8`. Read missing sections separately if the output is truncated.

```text
python -B -X utf8 scripts/design.py search "dependency direction"
python -B -X utf8 scripts/design.py retrieve check-dependencies
python -B -X utf8 scripts/design.py list -c review
```

If a query misses, try a different description of the operation or browse the catalog. When Python is unavailable use the catalog and linked files directly. State a real coverage gap. Never cite an unread article.

## Decide before implementation

1. Identify the applicable rule, actual owner, public promise and consumers. Distinguish who decides, who executes, who observes and what counts as completion. For existing code trace actual entry points, registrations and bypasses. For a design based on a prompt mark assumptions.
2. Start with the smallest adequate implementation, including keeping working code. Compare an alternative against the same change, failure and resource constraints. Explain what the caller must know in each case. Use a pattern only for a real variation or invariant. Give a reason to reject it when a function, table or existing mechanism suffices.
3. Check normal execution and the failure that separates the alternatives. Account for repeated or late commands, missing responses, ownership transfer and compatibility where relevant. Identify a check that fails on the bad variant and succeeds on a valid neighbor.
4. Use [optimization-guidance](../optimization-guidance/SKILL.md) alongside this skill for algorithm and resource costs. Include actual preparation, I/O, processing and delivery. Check calls, retained state and contention across the changed boundary. A cleaner dependency graph alone establishes no speedup.

## Review and report

For an audit read the applicable local rules. Trace rule → evidence → consequence → minimal change → closure check. Keep coverage explicit for full audits. Preserve the distinction between an observed violation, an unanswered question and an optional improvement. A code smell only starts an investigation. A conforming solution needs no redesign.

For a plan, keep owners, stable finding identities and prior evidence. Use the active project's file and task conventions only when applicable. Respect requested chat-only output. Follow local disclosure and documentation rules. Report the checked version and any unverified scope. Distinguish proposed checks from executed ones.

In the requested deliverable tie each material design decision to the **exact ID of the article actually read**, the applicable condition and a discriminating example or verification. A short parenthesis beside the decision is enough. Respect explicit output constraints. Keep the answer proportional to the task.

For a repeated external effect, use [retry-effects](guides/systems/retry-effects.md) even when the prompt describes only one client. In the answer, distinguish receiver protection from the right to send. Name the retry owner, the atomic decision shared across restarts and the losing caller's action. If sending is unsafe, show how every path stays blocked until the outcome is resolved.

Run the offline examples from this skill directory after changing the guides or helper with `python -B -X utf8 -m unittest discover -s tests`.
