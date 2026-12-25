# Match a SQL index to the filter and ordering

Use this for selective ranges, deterministic top results, and pages that get slower as the offset grows.

## Start with a query shape

Suppose each event has a non-null timestamp and an ID unique within its tenant. For a page in time order, bind both bounds in the column's units. For calendar dates, calculate the correct local boundaries and convert to the stored time zone. A local day can have a different duration during clock changes.

```sql
SELECT id, created_at
FROM events
WHERE tenant_id = :tenant
  AND created_at >= :start_time
  AND created_at < :end_time
ORDER BY created_at, id
LIMIT :page_size;
```

Keeping the indexed column bare can allow a range scan. Wrapping it in a conversion or comparing incompatible types may prevent that access path. An existing functional index may already support the expression.

A candidate B-tree for this query is `(tenant_id, created_at, id)`. The equality prefix restricts the tenant, the next key bounds the range, and the ID breaks ties. Inspect existing indexes before proposing schema changes. [PostgreSQL multicolumn indexes](https://www.postgresql.org/docs/current/indexes-multicolumn.html) describes how column order affects scanning.

## Continue after the last key

Where ordered row comparison has the required semantics, add this predicate inside the original `WHERE` for the next ascending page.

```sql
AND (created_at, id) > (:last_time, :last_id)
```

An equivalent expression for these non-null keys is `created_at > :last_time OR (created_at = :last_time AND id > :last_id)` inside parentheses. Preserve all filters. Descending or mixed order, nulls, and changing data require an explicit cursor and consistency policy. A cursor cannot provide arbitrary page numbers by itself.

## Index a stable subset or cover the result

Suppose most jobs have completed and the application repeatedly asks for the oldest ready job. A candidate PostgreSQL index definition for a synthetic test schema is shown below. Treat schema changes as a separate decision.

```sql
CREATE INDEX jobs_ready_order
ON jobs (tenant_id, created_at, id)
WHERE state = 'ready';
```

The partial index omits completed rows. A predicate such as `state = 'ready'` in the query can establish eligibility. A generic plan for `state = :state` cannot assume the same condition for every binding. Inspect the actual prepared execution and how often updates cross the predicate. See [partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html).

For read-only queries, a narrow projected column in `INCLUDE` may save heap visits without changing search order. Price the extra storage, cache footprint and write cost. An [index-only scan](https://www.postgresql.org/docs/current/indexes-index-only-scans.html) still needs heap visibility checks for pages whose visibility map bit is clear. Check heap fetches on recently modified data. A [locking claim](reduce-lock-contention.md) must visit the row to lock it.

## Evaluate the trade-off

An ideal ordered B-tree scan descends once, then reads neighboring entries. Charge for all scanned entries, residual filters, table fetches, and returned bytes. Large [offsets](https://www.postgresql.org/docs/current/queries-limit.html) can require computing discarded rows. An index also consumes storage, cache capacity, and write work.

**Verify** identical timestamps across a page break, missing tenants, exact boundaries, and a highly skewed tenant. Compare plans and write costs. Keep offset pagination for small arbitrary jumps if that is the required behavior.
