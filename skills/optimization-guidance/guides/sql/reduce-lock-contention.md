# Reduce lock contention without losing work

Use this when database sessions block, several workers compete for the same rows, or a write slows down as concurrency rises.

## Identify what a waiter needs

Separate waiting to acquire a client connection from waiting inside a transaction. For an authorized PostgreSQL session, [pg_blocking_pids](https://www.postgresql.org/docs/current/functions-info.html) can identify sessions blocking a lock acquisition. A sample can miss a short wait. Trace transaction age, statement order and work done between statements. Inspect foreign keys, triggers and implicit locks too.

Two transfers can each update one account and then wait for the other's account. Acquire required locks in a common order across all writers, for example by increasing full account key, before issuing order-sensitive effects. Recheck the business condition under the lock. A sorted list passed to an arbitrary update statement does not guarantee the engine's lock order.

Keep independent network calls and expensive preparation outside the locked interval. Do not split a transaction whose writes must commit atomically. If one exclusive row lock is held for 40 ms by each operation, at most about 25 such operations can cross that row per second even with unlimited connections.

## Allow competing workers to claim different jobs

The following PostgreSQL example assumes that jobs are independent, an ID is unique within its tenant, and the caller may skip a locked job. Each claim receives a new token. The worker commits the short claim before processing its payload.

```sql
WITH candidate AS (
    SELECT tenant_id, id
    FROM jobs
    WHERE tenant_id = :tenant AND state = 'ready'
    ORDER BY created_at, id
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
UPDATE jobs AS j
SET state = 'running', claim_token = :token, lease_until = :expiry
FROM candidate AS c
WHERE j.tenant_id = c.tenant_id AND j.id = c.id
RETURNING j.id, j.claim_token;
```

Require the same tenant, ID, running state and current token on completion. Define the expiry clock, renewal policy and recovery operation before using leases. If expiry alone ends ownership, check that deadline too. A recovered job must receive a different token. A guarded completion prevents an obsolete worker from overwriting a new claim. External side effects still need idempotency or reconciliation.

**DON'T** use [SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html) for a complete report or strict first-in-first-out delivery. No returned row can mean that all matching jobs are locked. Under contention a worker may scan many entries, skip old work repeatedly, or wait for a table lock. Test fairness and inspect [a partial index](design-indexes.md) if ready jobs are rare.

## Handle aborted work

For retryable serialization failures, restart the entire transaction, including reads and decisions, within a bounded deadline. Check the engine's error classification and external effects. A lost commit acknowledgement needs reconciliation. See PostgreSQL on [consistent lock ordering](https://www.postgresql.org/docs/current/explicit-locking.html) and [retrying transactions](https://www.postgresql.org/docs/current/mvcc-serialization-failure-handling.html).

**Verify** with two sessions and controlled interleavings. Hold the oldest row in one session, claim a different row in the other, then roll the first back. Check the original row becomes eligible. Test a stale token after reassignment, a tenant with the same local ID, cancellation, and recovery after a worker exits.
