# Bound slow subscribers and retain terminal results safely

Use this when consumers observe the same stream independently, a slow write stalls the producer, or clients reconnect during cleanup.

## Choose a delivery contract

A work queue hands one job to one worker. Independent subscribers need their own progress positions or copies. With two clients, removing an item for the fast reader must leave it available to the other while the delivery guarantee holds.

| Contract | When a reader falls behind |
| --- | --- |
| Latest progress only | Replace obsolete progress for that key and expose its version |
| Every event, recoverable from storage | Stop buffering at the limit and resume from the verified sequence in durable storage |
| Every event, no other copy | Apply backpressure or fail explicitly according to the contract |
| Terminal status after reconnect | Retain a bounded result or a durable reference until the agreed expiry |

Set limits for clients, pending events, **encoded bytes**, age, work in flight and retained results. Set a separate maximum for one payload. An entry count of ten admits ten arbitrarily large messages without a byte bound. Measure bytes after encoding including overhead, or reserve a proven upper bound before encoding. Budget temporary encoders and transport buffers separately.

## Isolate slow writes

Append an immutable record with a sequence, then notify readers. Perform blocking writes off the producer's critical section and off the event loop with a bounded number of writers. Keep one ordered write in flight per reader unless the protocol supports reordering. A pending write still owns its bytes. Acknowledgement and dequeue can differ. Advance the cursor at the contract's delivery boundary.

Consider a ring holding two records. After publishing sequences `1, 2, 3`, a reader that acknowledged `1` can consume `2, 3`. A reader still expecting `1` must recover or receive a gap indication. Silently starting at `2` loses data. Use a stream identity and sequence together so a restarted stream cannot inherit an old cursor.

Keep a terminal result independently of a current subscriber when reconnection is allowed. Expire it according to the retention rule. A cleanup callback for an old connection must verify its generation before removing a replacement. [Settle any running writer](bound-queues.md#release-resources-at-the-last-use) before recycling its buffers.

## Account for readers and bytes

For `k` clients, a shared bounded log of `B` bytes, `E` retained entries, `T` bytes of terminal storage including metadata and at most `w` active writers with `P` private bytes each, allow `O(B + E + k + T + wP)` live space for fixed-size records of metadata and one cursor per client. Include a cap on the number of terminal entries as well. Per-client buffers of size `B` instead require `O(kB)` payload. A retained slice can keep a much larger parent buffer live.

With constant-time sequence lookup, log admission and eviction are amortized constant operations per record because each record leaves once. Count encoding, notifications, each delivered byte, unsuccessful polls, recovery and cleanup separately. A broadcast to all `k` clients still has `k` deliveries. Coalesce only superseded observations under an explicit contract.

**Verify** [two readers with different speeds](../../tests/test_delivery.py), zero subscribers, a multibyte payload, eviction, replay, a reconnect racing cleanup and a terminal event larger than the budget.
