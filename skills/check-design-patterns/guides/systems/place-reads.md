# Put reads where the complete request is known

Use this when a view, mapper or event listener performs hidden I/O. Identify who owns the projection, authorization, snapshot, ordering and missing-value policy. A repository wrapper around a per-row lookup keeps its call count. Moving a bulk read into a renderer can still violate the boundary.

## Return data ready for consumption

Let the use case define the fields it needs. A query component can retrieve an authorized projection and assemble immutable results before rendering. Keep a required permission check at the point demanded by the contract. Group compatible requests by scope, version, endpoint and flush boundary. Deduplicate within each group and restore order, duplicates and missing results by the full composite key.

**Example.** One query returns ten rows. Six distinct keys are in group X and two in Y. With capacity four and one page per batch, expect `1 + ceil(6/4) + ceil(2/4) = 4` statements when there are no retries or extra checks. Pooling incompatible groups predicts three and can expose the wrong row. Replacing every query with a join can multiply two independent child collections. Aggregate each at its true key first.

A request-local index may be enough. A shared cache requires an identity and authorization scope, version, validity interval, invalidation owner and behavior during concurrent refill. Avoid retaining live ORM objects if deferred field access can reopen I/O. Bound the projection or stream by authorized partitions if materialization exceeds the memory budget.

**Verify** the complete output after serialization and all listeners, including duplicate keys, missing rows, identical IDs in different scopes and a stale refill. Assert no new database calls at the forbidden layer and check total calls separately. Consult [batch-reads](../../../optimization-guidance/guides/sql/batch-reads.md), [budget-external-calls](../../../optimization-guidance/guides/systems/budget-external-calls.md) and, when relevant, [share-cache-loads](../../../optimization-guidance/guides/systems/share-cache-loads.md) from optimization-guidance. A counting fake verifies calls. Server cost requires the real plan and workload.
