# Reduce Java heap use and allocation pressure

Use this before choosing Java types, container layouts, per-request buffers, or object lifetimes.

## Budget peak live data before writing the loop

Count shared inputs once, then add simultaneously live scratch, queue payloads, outputs, and temporary copies from resizing. For each array include its header and alignment when estimating the actual VM. Distinguish an array of references from the objects it points to. Object layout varies by runtime and configuration.

Two `int[1_000_000]` payloads occupy 8,000,000 bytes per active request. At 32 concurrent requests that is 256,000,000 bytes before headers. Reusing one shared read-only array across requests can change the calculation. Reusing one mutable scratch buffer across workers can corrupt results.

## Avoid a per-item allocation

If a breadth-first traversal visits each state once and the maximum number of states is known, store primitive IDs in a single queue. This Java example assumes a valid source and a complete adjacency array.

```java
static int[] distances(int[][] edges, int source) {
    int n = edges.length, head = 0, tail = 0;
    int[] dist = new int[n], queue = new int[n];
    java.util.Arrays.fill(dist, -1);
    dist[source] = 0;
    queue[tail] = source;
    ++tail;
    while (head < tail) {
        int u = queue[head];
        ++head;
        for (int v : edges[u]) {
            if (dist[v] >= 0) continue;
            dist[v] = dist[u] + 1;
            queue[tail] = v;
            ++tail;
        }
    }
    return dist;
}
```

Each reachable vertex enters the queue once. Unreachable vertices keep distance `-1`. The two arrays hold `8n` payload bytes and the traversal takes `O(V + E)` time including initialization. The returned array remains live after the queue becomes unreachable. A weighted algorithm allowing repeated insertions needs a different capacity bound.

When two layouts retain similar bytes, compare [the fields each pass actually touches](improve-locality.md). A compact representation can still require dependent memory reads.

## Check lifetime as well as size

- **DO** compare primitive arrays, packed flags, and flat tables with boxed collections at the actual density. Clear stale references. Bound thread-local scratch, caches, and pooled capacities.
- **DON'T** keep a very large, rarely reused buffer per worker to reduce a small allocation count. A sparse representation can be better than a huge direct-address array.

Track allocated bytes per operation and per second separately from retained bytes. At 20,000 operations per second, 2 KiB each produces about 39 MiB/s of allocation. Compare [collection behavior](measure-java-gc.md), thread stacks, direct buffers, class metadata, and process memory.

**Verify** repeated small inputs after one large input, competing workers, empty frontiers, and the largest live set. Use a general queue if the bound fails.
