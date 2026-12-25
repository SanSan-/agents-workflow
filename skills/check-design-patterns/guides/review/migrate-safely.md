# Change an implementation in reversible steps

Distinguish a refactoring that preserves observations from a deliberate contract change. Capture the accepted behavior first, including outputs, error mapping, ordering, side effects, identities, deadlines and active operations. Record any intentional difference separately. For a local private change a small edit and direct regression test may be enough.

## Stage a consequential replacement

1. Characterize the old public entry point with a known case, boundary and failure. Identify every active caller, job, serialized message and stored schema.
2. Place the existing implementation behind the narrowest compatible entry point. Leave routing unchanged and check the original trace.
3. Compare both implementations with the same captured inputs, time and configuration. For writes compare proposed commands using controlled doubles or a side-effect-free evaluator. Never issue both live effects for comparison.
4. Switch a bounded cohort only with appropriate authority. Persist which implementation owns each in-flight command across retries and restarts. Preserve identity and routing through the handover.
5. Move remaining traffic after acceptance. Retire the old route only once consumers migrate, old work drains, durable records remain readable and the rollback window expires.

**Example.** A replacement carrier accepts dimensions in different units. Compare normalized labels, rounding and rejection codes offline. A timeout after a real booking cannot safely fall through to the other carrier. Resolve it with the recorded owner. See [unknown outcomes](../systems/retry-effects.md).

**Rollback** defines a trigger, who can stop new routing, and who finishes each already accepted request. A flag cannot undo an irreversible write. Use compatible expand/migrate/contract changes for shared records, or define explicit recovery if reads cannot roll back.

**Verify** mixed-version clients, one failure on each side of a commit, switchback with pending work and one owner per effect. Compare individual additions, losses and changed results. Equal totals can conceal a swap. Budget simultaneous implementations and duplicated reads with [compare-costs](../../../optimization-guidance/guides/design/compare-costs.md).
