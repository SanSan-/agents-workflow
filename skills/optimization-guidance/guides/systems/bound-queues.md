# Bound queue growth and waiting time

Use this to handle bursts, apply backpressure, and prevent queued work from consuming all available memory.

## Derive a starting capacity

If arrivals reach 1,200 jobs per second for two seconds and consumers sustain 1,000, about 400 jobs accumulate from an empty queue under those assumptions. At 64 KiB retained per job this adds 25 MiB before container overhead and running jobs. Draining 400 jobs at 1,000 per second takes about 0.4 seconds with no arrivals. Continuing arrivals reduce the net drain rate.

A finite queue cannot absorb sustained demand above service capacity. Choose a count limit, a byte limit for variable payloads, and a waiting deadline from the latency budget.

```text
admit(job):
    reject or defer if its deadline has expired
    reserve its byte budget within the remaining time
    try to enqueue within the remaining time
    on failure release reserved bytes and report the outcome
```

For a queue-only byte limit, release the reservation when the job leaves the queue. If the limit includes running jobs, release it when the job finishes or is discarded. Resolve cancellation and dequeue races so each reservation is released exactly once. A queue slot becomes free at dequeue. Oversized jobs need a separate bounded route or an explicit rejection.

## Preserve overload semantics

- **DO** slow the producer when upstream can wait safely. Otherwise reject explicitly, persist to an authorized durable channel, or coalesce superseded work if the contract permits it.
- **DO** preserve per-key order when visible. FIFO dispatch alone cannot guarantee completion order across workers.
- **DON'T** hide excess work in unbounded pending futures, retries, or an additional executor queue. Keep admission and shutdown observable.

[ThreadPoolExecutor queue policies](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html) affect whether submitted work creates workers or queues up. The [Google SRE guide to cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) describes overload effects.

**Verify** capacity one, saturation, cancellation during a wait, a large payload, consumer failure, recovery after a burst, and shutdown with accepted work. Measure queue age, queued bytes, admitted and completed rates, and rejected work.

## Release resources at the last use

Give each accepted job one completion record. Under a lock or an atomic state transition, allow exactly one of two paths to take responsibility for it.

- A rejected submission or a confirmed removal before start transitions from pending to settled. Return the reserved bytes and decrement outstanding work once. A worker must claim pending work before accessing it.
- A worker that claims the job transitions from pending to running. On success or failure it settles in cleanup after the last use. A caller cancelling its wait can request a stop. Keep running bytes and external handles reserved until actual worker completion or confirmed termination.

Handle execution inline during submission. If the command throws after settling, a catch around submission must not release again. Record the failure before signaling completion. When shutdown returns unstarted jobs, account for every one. Complete callbacks outside the lock. A task that transfers ownership to another stage needs an explicit handoff.

With constant-size records, each transition costs constant local work plus synchronization and cleanup. A queue scan to remove a job may cost `O(q)` for `q` pending jobs. Retain `O(q + r)` records for `r` running jobs plus the actual payload and any pending completions. [Test dispatch and cancellation](../../tests/test_delivery.py) with a controlled worker pause, inline failure, rejection and repeated cleanup. For multiple independent readers, [bound subscriber lag](bound-subscriber-lag.md).
