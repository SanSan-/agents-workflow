# Bound database concurrency across callers

Use a shared bounded connection pool for concurrent database access and match admission to the database's sustainable capacity.

## Budget all clients together

Find the existing driver or framework pool first. Include every process, background worker, replica, rolling deployment overlap, and reserved administrative capacity. Avoid placing a redundant pool above a managed one.

Suppose the service can use at most 80 sessions after other reservations. Six instances with a limit of 12 consume up to 72. During a rollout, seven instances at that setting can reach 84. That exceeds the budget even if six instances are usually idle.

## Shorten the time a connection is held

```text
validate input and prepare keys
with an admission permit acquired within the deadline:
    borrow a connection with a bounded wait
    try:
        execute the required transaction and consume its results
        commit or roll back according to the transaction contract
    finally:
        return the connection in a reusable state or discard it
perform independent work
```

Always release admission on acquisition failure, rollback, cancellation, or cleanup failure. Use scoped resource management. Keep unrelated network requests, user waits, and CPU-heavy transformations outside the lease. Streaming a cursor can hold its connection until the consumer finishes.

**DON'T** hold one connection while waiting for a task that needs another from the same exhausted pool. Reuse the transaction sequentially where valid. Otherwise finish the transaction and return the connection before waiting for independent work.

## Choose a working pool size

Report three quantities separately, even in a short answer.

1. **Ceiling.** For a shared budget of B sessions and at most N identical pools active together, each pool can use at most `floor(B / N)` with equal limits. For unequal limits, check their sum at every deployment stage.
2. **Mean occupancy.** For one pool in steady state, multiply successful checkouts per second by mean seconds from checkout to return or discard. Count every lease, including those for operations that fail. Exclude time waiting to acquire a connection. At 400 checkouts per second and 20 ms per lease, eight connections are busy on average. Bursts can still fill the pool.
3. **Working size.** Cap the upstream queue. Compare candidate limits up to the ceiling at the same representative arrival rate, mix and bursts. Record active sessions, acquisition waits, hold times, database lock waits, timeouts and useful completions per second. Choose the smallest tested limit that meets the throughput, latency and error targets. If more sessions only increase lock waits, investigate contention. If no limit qualifies or measurements are missing, leave the working size open.

Recheck after [batching reads](batch-reads.md) or [writes](batch-writes.md). See [HikariCP pool sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing).

**Verify** one slow transaction, burst arrivals, cancelled acquisition, a connection error, and a saturated dependency. Pool occupancy must recover after failure. Keep single-use connections for isolated operations when a long-lived pool cannot be reused.
