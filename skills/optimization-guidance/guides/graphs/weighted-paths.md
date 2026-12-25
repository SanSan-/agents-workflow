# Choose a frontier for weighted shortest paths

Use this when first discovery can be suboptimal or a path carries a limited resource in addition to distance.

## Select the frontier

- For weights 0 and 1, push strict zero-cost improvements to the front and unit-cost improvements to the back. The two adjacent distance layers preserve order. With stale labels discarded and each settled vertex expanded once, time is `O(V + E)`.
- For small bounded integer costs, check [cyclic buckets](reweight-transitions.md).
- For general nonnegative costs, use Dijkstra's algorithm. Preserve local distance types and queue layout. A heap can hold duplicate labels when decreasing a key is expensive.

```python
from heapq import heappush, heappop

def distance(graph, source, target):
    dist = [float("inf")] * len(graph)
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        cost, u = heappop(heap)
        if cost != dist[u]:
            continue
        if u == target:
            return cost
        for v, weight in graph[u]:
            candidate = cost + weight
            if candidate < dist[v]:
                dist[v] = candidate
                heappush(heap, (candidate, v))
    return None
```

The example uses integer vertices. Check freshness before the goal. At most `E` successful relaxations add entries beyond the source. Heap work is `O(E log(E + 2))` plus `O(V)` initialization. Keep up to `O(V + E)` working words for distances and pending entries. A dense graph may favor `V` minimum scans for `O(V² + E)` time and `O(V)` working memory.

## Check the state identity

A cheaper arrival with no remaining transfers may be worse than a costlier arrival that can still continue. Include the resource in the state or prove dominance on both cost and prospective moves. Count the expanded graph. Bound distances before packing priorities.

**Fallback.** For negative weights use a compatible algorithm or a proven potential. Test a direct edge of cost 9 against two edges of costs 1 and 2, plus equal distances, zero-cost cycles, and an unreachable goal.
