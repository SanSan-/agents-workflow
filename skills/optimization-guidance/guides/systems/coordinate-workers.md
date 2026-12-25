# Choose how workers exchange work and signal completion

Use this when threads wait for one another, contend over shared state, or discover more work as they run.

## Draw the wait dependencies

For each wait, identify the resource held, the event awaited, and the worker that can deliver it. Trace cancellation and failure too.

| Relationship | Start with | Failure to check |
| --- | --- | --- |
| Producer and consumer run at different rates | [Bounded queue](bound-queues.md) with explicit admission | Waiting on a full queue while holding a resource consumers need |
| B depends on A's result | Completion signal or continuation | A fails and never signals completion |
| Independent work shares a scarce resource | Bounded permits or an existing pool | Permits lost on exceptional exits |
| Workers update one invariant | One owner, atomic operation, or short critical section | Individually safe containers leave a combined update inconsistent |
| Identical requests overlap | Share one in-flight computation per compatible key | A cancelled caller terminates work needed by others |

**DO** break cycles before adding buffering. Four parents on a four-worker executor can each submit a child and wait. Every child stays queued indefinitely. Compose dependent stages or free the parent worker before waiting. A larger queue cannot free a worker.

If the shared result survives an update, [protect the cache from a stale fill](share-cache-loads.md). A single in-flight computation per key cannot establish freshness by itself.

## Account for dynamically discovered work

```text
under the same coordination used to close admission and detect completion:
    reject an external submission if admission is closed
    skip an already reserved key
    reserve the new key and increment outstanding work
publish the task outside the critical section
if publication fails:
    undo the reservation and accounting or record a terminal failure
when a task ends:
    publish any children before completing the parent
    decrement outstanding work even on error
```

Coordinate reservation and failure so another caller cannot mistake a failed publication for success. Completion requires closed external admission and zero outstanding work in the same consistent observation. Otherwise an external producer can pass the admission check, pause before incrementing the counter, and publish after a false completion. An empty queue can coexist with running producers.

**Cost.** Charge for work submitted, coordination, and the longest dependency chain. With total processor work `W` on `p` workers, elapsed time is bounded below by both `W/p` and the longest chain. Shared locks, data movement, and queueing add delay.

**Verify** one worker, a full queue, duplicate discovery, a failed producer, interrupted consumers, and shutdown. Use controlled synchronization points to reproduce interleavings.
