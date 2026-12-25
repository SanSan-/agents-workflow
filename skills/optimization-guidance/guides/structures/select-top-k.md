# Select a rank or keep the top k items

Use this when a full sort exists only to find a cutoff, a median, or a bounded result set.

## Choose how much order to maintain

For a fixed array and one rank, partition around a pivot. Continue only in the part containing the target. Randomized pivots give expected linear work, with quadratic worst cases for repeated bad splits. A three-way partition can end immediately in a block of duplicates. Include a copy when input mutation is forbidden.

For an unbounded stream, keep a min-heap of the largest `k` values.

```python
from heapq import heappush, heapreplace

def largest(values, k):
    if k <= 0:
        return []
    heap = []
    for value in values:
        if len(heap) < k:
            heappush(heap, value)
        elif value > heap[0]:
            heapreplace(heap, value)
    return heap
```

Once full, the smallest retained value is the admission threshold. The returned heap has no sorted-output guarantee. For ordered output add a final `O(k log k)` sort. Attach a stable tie key for identifiable records.

The loop performs `n` checks. Each insertion or replacement moves at most one path of height `O(log(k + 1))`. At most `min(n,k)` entries are live.

## Keep heap size honest

For a sliding median with two heaps, maintain logical sizes separately from backing array lengths. Purge stale roots before reading or rebalancing. An increasing stream can bury expired values and grow physical memory with history length.

**Fallback.** Rebuild when measured stale pressure justifies it, or use [ranked frequencies](rank-sums.md) when the key universe is known. Compare `k = 1`, `k ≥ n`, duplicate cutoffs, sorted inputs, and a stream with no replacements after warmup.
