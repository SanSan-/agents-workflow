# Batch writes without changing the transaction contract

Use this when repeated inserts or updates spend time on per-row preparation, network waits, or commits.

## Separate batching from committing

First look for one set-based operation with the required filter. For independent changes with different parameters, prepare one statement and bind each record. Preserve input order if repeated keys depend on earlier rows. This conditional update expects one unique row per tenant and ID.

```sql
UPDATE records
SET value = :value, version = version + 1
WHERE tenant_id = :tenant AND id = :id AND version = :expected;
```

A version mismatch must remain observable. A last-write-wins upsert is a different contract.

```text
within the existing transaction owner:
    for each bounded group, including the final partial group:
        bind each record and save its original position
        execute the batch and inspect every outcome
        if any required update failed or cannot be confirmed:
            apply the transaction owner's failure policy
            stop if the request must roll back
    commit only at the agreed boundary and only if allowed
```

When transactions overlap on keys, [check lock ordering and the retry boundary](reduce-lock-contention.md) before increasing the batch size.

## Handle partial failure

**DO** distinguish a count of zero, successful execution with an unknown count, and failure. JDBC drivers can stop or continue after a failed item. Check the [JDBC batch contract](https://docs.oracle.com/en/java/javase/21/docs/api/java.sql/java/sql/Statement.html). If exact counts matter, choose a result-returning statement or checked per-row execution up front.

For an atomic update of two rows, outcomes `[1, SUCCESS_NO_INFO]` confirm one affected row only for the first command. The second command ran, but its count is unknown. Do not issue it again to discover the count. If verification is impossible, have the owner [roll back the transaction](https://docs.oracle.com/en/java/javase/21/docs/api/java.sql/java/sql/Connection.html) before any safe retry. Confirm the rollback and account for effects outside the transaction.

**DON'T** replay the entire batch after a lost commit acknowledgement without an idempotency or reconciliation mechanism. For an atomic request, propagate a rollback to the transaction owner. Committing each chunk changes visibility and partial-failure behavior.

## Tune bounded groups

For `n` compatible records and capacity `b > 0`, filling every group except the last gives `ceil(n/b)` submissions and `n` bindings. Byte limits, deadlines or transaction boundaries can force extra submissions. The driver may issue multiple wire operations per submission. Account for buffered parameter bytes, locks held until transaction end, logging, index maintenance, and replication lag. Limit time waiting for a batch to fill.

**Verify** the final short batch, repeated keys, a stale version, a failure in the middle, cancellation, and ambiguous completion. Measure completed transactions per second, lock waits, and tail latency alongside statement counts.
