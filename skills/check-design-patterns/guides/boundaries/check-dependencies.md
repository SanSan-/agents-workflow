# Check dependency direction with a witness

Read the actual rule. Distinguish a forbidden import, any static path, a cycle, exposure of a private type in a public API, and a runtime interaction. Map names to the units in the rule. A type graph, a package graph and a service call graph answer different questions.

## Give a complete verdict

Even a short answer about closing a dependency finding needs three facts. Give them together.

1. State the rule, evidence and offending path or the scope of a clean result. Report a cycle separately if the target can reach the source.
2. For a violation, specify which edge to cut and who will supply the missing behavior. Recheck the whole forbidden direction after rebuilding.
3. Say explicitly whether the same call can still run. A type dependency and an invocation are different observations. A runtime restriction needs its own check.

**Example verdict.** Keep the finding open. The compiled graph contains `report → format → disk`. Make the caller supply a writer to the formatter, then verify that no path from report to disk remains. Writing to disk can still occur at runtime through the supplied writer.

## Trace the forbidden direction

Record each edge with provenance. For a direct ban inspect outgoing neighbors. For reachability follow outgoing edges from the source and retain predecessors until you find the target. A return path proves a cycle through these two units. A cycle elsewhere needs separate analysis. A partial or unresolved graph can prove a positive path but usually cannot prove its absence.

| Observed edges | Verdict for “core must never depend on store, even indirectly” |
|---|---|
| `core → store` and `store → core` | Direct violation and a cycle |
| `core → bridge → store` and `store → core` | Indirect violation and a cycle. Checking imports in core alone misses it |
| `app → core`, `app → store`, `store → core` only | No static path from core to store in this graph |

## Change who knows the type

For dependency inversion (DIP), let the consumer define the operation in its own vocabulary. Place concrete construction at the composition root. A reader function returning a domain value can suffice. Check exceptions, annotations, generics and factories for hidden concrete types. A callback may still invoke the store at runtime. A separate ban on I/O during calculation requires loading inputs before the call.

**Try** `python -B -X utf8 scripts/design.py path core store core:bridge bridge:store store:core` from the skill root. This helper examines only supplied edges. A missing path outside an incomplete sample remains unverified.

**Verify** the direct case, a two-hop bypass and a compliant composition. Recheck caller compatibility, returned values, exceptions and external call counts. For build enforcement see [architecture tests](../review/enforce-boundaries.md). For large graphs use [choose-traversal](../../../optimization-guidance/guides/graphs/choose-traversal.md) or [compress-dependencies](../../../optimization-guidance/guides/graphs/compress-dependencies.md) from optimization-guidance.
