# Order wrappers by the unit of work

Use this when composing cross-cutting behavior. For each layer write the unit it counts, operations it may skip, actions it must perform on exceptional exit and whether it may invoke the next step more than once.

- A Decorator adds behavior while preserving the public contract.
- A Proxy controls access, location or lifetime.
- A Chain of Responsibility may stop after a handler accepts a request. Define whether continuation is allowed and what a miss means.

These roles help explain ownership. A local function pipeline can implement them without a class per layer.

## Work from the required traces

Suppose every request including a denial needs one audit record, each source attempt needs a timer and access must be checked on hits. One valid outer-to-inner order is `audit → authorize → scoped cache → retry → time attempt → source`. Finalize auditing once on every exit. Cache only valid results with the right identity, permission scope and version. If audit is mandatory and fails, follow its own specified failure policy.

| Trace | Audit | Authorization | Cache lookups | Timed source attempts |
|---|---:|---:|---:|---:|
| Miss, transient failure, success | 1 | 1 | 1 | 2 |
| Valid hit | 1 | 1 | 1 | 0 |
| Access denied | 1 | 1 | 0 | 0 |

**Counterexamples.** A cache outside authorization can serve a revoked caller. Timing the whole retry loop collapses attempts. Retrying the audit wrapper duplicates records. Retrying a write after timeout needs [proof of safety](../systems/retry-effects.md).

**Verify** the exact event sequence with a fake source. Include a permanent failure, exhausted deadline, changed permissions and a stale cache fill. Check that failures leave no partial cached success. Use [share-cache-loads](../../../optimization-guidance/guides/systems/share-cache-loads.md) and [budget-external-calls](../../../optimization-guidance/guides/systems/budget-external-calls.md) to account for shared work and separate callers.
