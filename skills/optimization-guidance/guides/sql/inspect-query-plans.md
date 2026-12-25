# Read a SQL plan before changing the query

Use this when a query gets slower with more data, changes behavior by parameter, or accounts for many small calls.

## Start at the caller

For an unknown workload, [rank statements over one interval](rank-query-costs.md). Save the original plan, bind types and row counts before changing the query. Compare the revised plan under the same data distribution and parameter values.

Capture the SQL the driver actually sends, including implicit object loading and pagination counts. Use representative parameter types and value distributions without exposing private values. Count calls per completed operation. A 2 ms statement repeated 500 times in series accounts for about one second before other work. Check [N+1 queries](batch-reads.md) before tuning the statement in isolation.

## Read an estimated plan first

The following PostgreSQL example uses an integer time axis and synthetic data. Application queries should bind typed parameters.

```sql
EXPLAIN
SELECT id, created_at
FROM events
WHERE tenant_id = 7
  AND created_at >= 1000
  AND created_at < 2000
ORDER BY created_at, id
LIMIT 50;
```

For a safe read on an authorized test dataset, replace `EXPLAIN` with `EXPLAIN (ANALYZE, BUFFERS)` to inspect actual rows, loops, and buffer activity. [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html) executes the statement with `ANALYZE`. Even a read can invoke functions with side effects. Stay with estimates when execution is outside scope.

## Decide what to change

| Observation | Check next |
| --- | --- |
| Rows estimated and observed differ substantially | Data skew, correlated predicates, stale statistics, bind types, and parameter-sensitive plans |
| An inner scan returns 30 rows over 5,000 loops | About 150,000 rows emitted by that node. Inspect rows rejected as well. Consider preaggregation or a different join path. |
| Large sort before a small limit | Ordering, deterministic ties, and a [matching access path](design-indexes.md) |
| Sort or hash work spills | Rows and column widths before the operation, memory per operator, and concurrent workers |
| Server time is low but callers wait | Pool acquisition, locks, result decoding, transfer size, or repeated round trips |

In PostgreSQL, repeated nodes report actual rows and times per loop on average. Parent timings can include children. Avoid summing the entire tree. [Reading PostgreSQL plans](https://www.postgresql.org/docs/current/using-explain.html) explains these units.

**Verify** actual results, calls, rows, bytes, temporary storage, and total latency with common, rare, absent, and unusually large keys. A sequential scan may be the right choice for a large fraction of a table. Keep plan changes provisional until measured on the target engine.
