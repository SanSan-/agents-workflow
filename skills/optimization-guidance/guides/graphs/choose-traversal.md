# Visit only reachable states in the right order

Use this for equal-cost paths, implicit state spaces, topological evaluation, and bounded frontiers.

## Use the cheapest valid order

For equal positive edge costs, breadth-first search first discovers a vertex at minimum hop count. Mark it when adding it to the queue. With multiple sources, seed all distinct sources at distance zero. Check whether the target is a source before expanding anything.

```text
head = tail = depth = 0
for source in sources:
    if visited[source]: continue
    visited[source] = true
    queue[tail] = source
    tail += 1
while head < tail:
    end = tail
    while head < end:
        current = queue[head]
        head += 1
        for v in neighbors(current):
            if visited[v]: continue
            visited[v] = true
            queue[tail] = v
            tail += 1
    depth += 1
```

Initialize `visited` to false. Each seed has depth zero. Every neighbor first added during a layer has distance `depth + 1` in hops. For a one-vertex self-loop, marking the seed prevents a second insertion into a one-slot queue.

One array of capacity `V` suffices when each state can enter once. Save the layer end to separate newly discovered nodes. Encoding a grid cell as `row × columns + column` avoids an object per entry. Prove the product fits and keep distinct resource states separate.

With adjacency lists, each reachable vertex and outgoing edge is processed once. Including visited initialization, the upper bound is `O(V + E)` time and `O(V)` extra space. For implicit graphs, include failed neighbor generation attempts. Avoid materializing unreachable transitions.

## Use dependency order for a DAG

On a directed acyclic graph, process zero-indegree vertices first. Decrement each outgoing neighbor's remaining indegree once per edge. If all vertices are processed, every predecessor is final when its dependent is evaluated. This also works for shortest paths with negative weights. A short processed count reveals a cycle.

**Fallback.** Weighted edges can make first discovery suboptimal. Use [weighted paths](weighted-paths.md). If cycles share the same accumulated result, consider [component compression](compress-dependencies.md).

**Verify** disconnected components, duplicate seeds, parallel edges, a self-loop, and a deep chain that would exhaust a recursive traversal.
