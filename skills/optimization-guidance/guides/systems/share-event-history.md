# Share overlapping event windows without changing their results

Use this when several consumers read the same history or when each update copies a growing prefix. Identify which inputs can be shared and which decisions depend on a consumer's own state.

## Merge reads while preserving visibility

Group by source, access scope, version, interpretation and ordering. For each group sort half-open ranges by start. Extend the current read through the maximum end while the next start is at most that end. Skip empty ranges. Keep each request's original start, exclusive end, warmup, output order and stop condition. Partition a large union into bounded pages.

With ranges `[2,6)`, `[4,8)` and `[10,11)`, read `[2,8)` and `[10,11)`. At one event per position this reads seven events and delivers nine. A consumer ending at 6 must never observe event 6, even inside preprocessing. Fetching a future row into memory does not make its value available to an earlier decision.

Use a stable sequence for equal timestamps. Time gaps need explicit range membership. Restore each consumer's own initial state. A pure transform can run once for identical dependencies. A stateful decision can run once only when its full initial state, inputs, order and cutoffs agree. Preserve separate updates when those conditions differ. Cache completed projections under complete identities, validate them and recompute only missing or invalid results.

## Share immutable storage

Copying the first `i` events after every append writes `n(n + 1)/2` entries. Instead, seal full pages, retain a bounded mutable tail and give readers immutable snapshots. One implementation uses an append-only directory of immutable pages with stable offsets. Publish a range descriptor including its version, end offset and a frozen copy of any partial tail. Keep pages alive until all referencing snapshots close. Never recycle a slot visible through an old descriptor. On correction copy the affected pages into a new version. A flat directory copy on correction costs one reference per page. An old snapshot can pin later pages through a shared directory even when its end offset hides them. Partition the directory or rotate generations when retention matters.

At page capacity `B`, appending `n` values and publishing `s` snapshots costs `O(n + sB)` element writes if directory growth is amortized and each descriptor references a stable directory. Copying the list of page references on every publish adds up to `O(s × ceil(n/B))` work. Account for it if that is the actual layout. Count pinned pages, directories, private tails, live descriptors and simultaneous replacement versions. A slow reader can pin the entire history. Apply [a lag limit](bound-subscriber-lag.md) or spill under the storage contract.

## Compact only when consumers allow it

Consecutive passive observations with identical scope, state and result can sometimes be stored as a run with multiplicity and endpoints. Preserve any required timestamps, local sequence, counts or digest before compression. Commands, authorization, state changes, corrections and terminal events break the run. If consumers need every payload, keep lossless records. Equal timestamps alone never identify duplicates.

## Compare the workload

Sorting `q` ranges costs `O(q log(q + 1))` time and `O(q)` descriptors. Merging uses one pass. Charge source seeks and [external calls](budget-external-calls.md) separately. With `u` sorted events read once, a sweep of sorted start and stop boundaries and a list of active readers with constant-time insertion and removal costs `O(u + q + d)` after sorting, where `d` counts actual deliveries. Include each reader's transition cost. Testing every window at every event instead costs `O(uq)`. If only a total is requested, seek a prefix or range aggregate before paying for `d`. If every delivery is required, writing them already costs `Ω(d)`.

**Verify** [a merged read against independent reads](../../tests/test_history.py). Compare exact sequences and final results per consumer. Include overlapping, nested, touching and disjoint intervals, missing positions, two events at one time, old readers after a correction and an action between two identical observations.
