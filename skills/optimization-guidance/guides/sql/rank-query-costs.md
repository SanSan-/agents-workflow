# Find the SQL statements that cost the most per workload

Use this when many statements contribute to one operation, a query is individually fast, or the database is busy without an obvious slow query.

## Attribute the load before opening a plan

Trace one complete operation through lazy loading and serialization. Keep track of useful completions, calls, transferred rows, bytes and time waiting for a connection. Compare the same interval with server-side statement totals. A 2 ms read repeated 10,000 times contributes 20 seconds of execution. A 500 ms report run twice contributes one second. The report can still set a user's deadline.

Where PostgreSQL already exposes [pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html), use two authorized snapshots. This example assumes the listed columns exist and scopes the sample to the current database and role. Bind the application role explicitly when observing on behalf of a different identity and only within the allowed scope.

```sql
SELECT dbid, userid, toplevel, queryid, calls, total_exec_time,
       rows, shared_blks_read, temp_blks_written
FROM pg_stat_statements
WHERE dbid = (SELECT oid FROM pg_database WHERE datname = current_database())
  AND userid = (SELECT oid FROM pg_roles WHERE rolname = current_user)
  AND toplevel;
```

Match both samples on database, role, top-level flag and statement identifier within the same server and statistics epoch. Exclude entries affected by resets, eviction or replacement. Check collection start times when available. A nondecreasing counter alone cannot rule out a reset. Keep unmatched rows separate. Avoid resetting shared statistics for a comparison.

```text
calls = end.calls - start.calls
execution_ms = end.total_exec_time - start.total_exec_time
mean_ms = execution_ms / calls                  when calls > 0
calls_per_result = calls / completed_results    when completions > 0
```

Calls per result requires attribution to the same workload. Concurrent tenants or background jobs can share a normalized statement. Separate them with application traces or an isolated replay. Server execution totals overlap across sessions. They exclude client queueing and cannot supply latency percentiles. Keep nested and top-level work separate to avoid double counting.

## Pick the next investigation

| Observation in the window | Next step |
| --- | --- |
| Call count grows with every returned parent | [Batch compatible reads](batch-reads.md) and check the serializer |
| Few calls, many blocks or temporary writes | Inspect [actual rows and spills](inspect-query-plans.md) on a safe sample |
| Few returned rows, many examined | Check [filter and index order](design-indexes.md) and parameter skew |
| Execution is short but the operation waits | Split [pool acquisition](pool-connections.md) from [database locks](reduce-lock-contention.md) |

For `s` statement groups, matching two snapshots with a hash table takes expected `O(s)` work and `O(s)` storage. Keep a heap of `k` leaders for `O(s log(k + 1))` ranking work if a full ordering is unnecessary. Include collection and transfer overhead.

**Fallback.** If counters are unavailable, count statements around a representative caller. No extension or logging change is required. Check a rare expensive query, a frequent cheap query, zero calls, a reset, and two parameter values with different plans.
