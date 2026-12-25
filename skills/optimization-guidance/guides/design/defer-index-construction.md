# Build an index on the first query that needs it

Use this when a costly shared structure serves a small fraction of requests or the data already has useful order.

## Recognize cheap cases while reading

Track order, length, extrema, and other necessary summaries during a required pass. A new scan solely to discover a shortcut has a cost. Reuse an existing prefix, a known global bound, or the result of a neighboring query only if its assumptions still hold.

```text
for request in requests:
    if a summary proves the answer:
        emit the exact result
    else if scanning this slice costs less:
        emit scan(request)
    else:
        index = get_or_build_consistent_index(version)
        emit index.answer(request)
```

If all cheap tests cost `O(1)`, `q` requests include scans over `L` total items and `h` indexed queries. A shared immutable index with build time `P` and query cost `B` takes `O(q + L + hB)` plus `P` only if it is built. Peak memory still needs the full index and construction scratch when `h > 0`.

## Split only at independent boundaries

Prove that replacing any cross-boundary choice with local choices preserves feasibility, objective, and any requested count. If choices interact at the boundary, keep enough endpoint states to compose neighboring summaries. A query spanning blocks then uses whole-block summaries plus the two partial edges.

For alternating classes of positions, a single swap can damage coverage. Consider shifting a maximal chain as a unit. Prove preservation of every interior contribution and check both ends and total price. If local preferences conflict, retain the general solver.

## Fallback and verification

Build eagerly if the first complex request would miss its deadline and the index fits the startup budget. In shared code, coalesce concurrent builds per version. Avoid exposing a half-built index.

Test no hard requests, a single late hard request, all hard requests, invalidation during construction, and ranges crossing exactly one boundary. Measure both the first response and the total run.
