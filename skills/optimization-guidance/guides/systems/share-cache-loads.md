# Share a cache miss and reject stale fills

Use this when independent calls repeat a read or a slow fill can overwrite newer data. First decide which results may be shared and how stale they may be.

## Specify a valid key and budget

Include identity and permission scope, all result-changing parameters, the data version, format and any time boundary. Sharing within a request may avoid cross-request invalidation entirely. Cache immutable values or account for defensive copies.

With hit fraction `h`, compare `lookup + (1 − h) × missCost + maintenance` with a direct load, in the same units per request. At 95% hits, a 1 ms lookup and a 40 ms miss cost about 3 ms on average before maintenance. The slowest requests can still be misses. Bound retained bytes, entries, outstanding loads and waiters. A limit of 1,000 objects averaging 100 KiB is about 98 MiB of payload and says little about a single exceptionally large entry.

## Handle an invalidation during a fill

A reader starts loading version 7. A writer commits version 8 and evicts the entry. If the reader then inserts version 7 into an empty slot, an old result has returned even though the writer invalidated correctly.

For a single owner with coherent notifications, let each key have a generation that changes on invalidation. Read a consistent version at the source. Register the in-flight operation before releasing coordination. Perform slow I/O outside the critical section.

```text
under coordination for key:
    if a valid entry exists: return it
    generation = current_generation(key)
    join or create a future for (key, generation)
outside coordination, the creator loads the value

under coordination for key:
    publish only on success if the generation still matches
    remove only the in-flight entry owned by this creator
outside coordination, complete or fail all attached waiters
```

Do not reuse a generation while an older load can still finish. A versioned key or a unique owner token avoids that race. Handle load failure and cancellation on every exit. Bound retries if the generation changes repeatedly. An old waiter may use the old value only when its read contract permits it. Otherwise revalidate or reload. A caller that times out must not cancel work still needed by others.

A local generation cannot close the gap between a remote commit and an invalidation notification. Multiple replicas can miss notifications or load stale data from a lagging reader. For strict freshness, validate against an authoritative version under the required consistency model or bypass the cache.

## Limit the miss path

Coalescing 200 simultaneous misses for one version can reduce 200 loads to one within a sharing scope. It leaves 200 replies and potentially 200 waiting contexts. Distinct keys still need [bounded admission](bound-queues.md). Keep an expiry policy for negative results. Distinguish an absent key from a timeout. Never serve errors as durable absence.

**Verify** with a delayed fill, a concurrent write, two scopes sharing one local ID, two generations completing in reverse order, a failed creator, a cancelled waiter, a cold restart and a flood of unique keys. Count actual source calls and check returned versions and retained bytes.

Compare [Azure's cache-aside pattern](https://learn.microsoft.com/azure/architecture/patterns/cache-aside) with [singleflight duplicate suppression](https://pkg.go.dev/golang.org/x/sync/singleflight). They address storage and simultaneous work respectively.
