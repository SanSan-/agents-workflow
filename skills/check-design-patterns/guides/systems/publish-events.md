# Choose delivery semantics for each subscriber

Start with the producer's success condition. Is an observer allowed to miss an event? Does it require every change in order, the current snapshot, or a synchronous veto before commit? A veto belongs to the decision path. A notification observes an accepted fact.

## Compare consumers independently

Suppose a sensor records readings. Billing must consume every interval. A live gauge needs only the latest reading per sensor. An in-process Observer works for a short, synchronous callback when shared failure and latency are acceptable. It cannot guarantee delivery after a crash. A slow customer must not silently change another subscriber's semantics.

- For an ordered durable stream define the partition key, sequence, retained history and per-consumer cursor. Apply and persist progress together when possible. On replay reject duplicates and detect sequence gaps. Serial dispatch alone cannot preserve completion order if workers overlap.
- For a replaceable snapshot keep at most the newest version per key. Discard late versions. Bound the number of keys and bytes. Dropping intermediate deltas is unsafe unless a later snapshot reconstructs their effect.
- For an offline subscriber size retention against the maximum outage and recovery rate. At 20 events per second for 60 seconds, at least 1,200 events accumulate. At 25 per second after recovery, net drain is 5 per second, so catch-up takes 240 seconds under constant rates.

Choose explicit behavior at the limit. Backpressure, durable spill with a budget, a replayable resync or refusal may be legal. An unbounded executor just moves the backlog.

**Verify** one paused subscriber, a fast one, duplicate replay, a gap, a restart and exhaustion of retention. Assert independent progress, final state and lag. Use [bound-subscriber-lag](../../../optimization-guidance/guides/systems/bound-subscriber-lag.md) and [share-event-history](../../../optimization-guidance/guides/systems/share-event-history.md). For the producer's commit gap see [durable handoff](deliver-changes.md).
