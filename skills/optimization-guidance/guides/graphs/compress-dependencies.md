# Compress repeated dependency evaluation

Use this when reachable graph components share a propagated result or constraints become active at different times.

## Restrict the graph before propagating

Trace dependencies from the requested results in the direction required by the recurrence. An intermediate node can matter even if it never appears in a query. If a node's result is the union of local labels and all reachable labels, mutually reachable nodes have the same closure.

1. Compute strongly connected components on the required subgraph.
2. Assign one result set to each component. Merge its direct labels.
3. Process dependencies before their consumers on the condensed acyclic graph. Stop a union once the requested mask is saturated.

```text
for component in dependency_first_order:
    result = direct[component]
    for dependency in dependencies[component]:
        result |= closed[dependency]
        if result == all_requested: break
    closed[component] = result
```

Own or copy any mutable storage that later stages still need. Distinct weights or edge-specific transformations can leave different results inside one component.

**Cost.** A linear component traversal takes `O(V + E)` time with `O(V)` extra traversal state. With `c` components, `e` condensed arcs and `b` words per result, initialization and merging take up to `O((c + e)b)` word operations. Store `O(cb)` result words and include the condensed graph if materialized.

## Respect effective time

When a constraint has only one possible value, propagate it and check conflicts. Before merging entities early, prove that all obligations before the actual link are still supplied and earlier outputs remain unchanged. Compute deadlines on the original identities before any safe substitution.

During evaluation of an interval ending at `R`, future activation times can share one marker only if every such time means inactive throughout this interval. Preserve exact times for later windows. If a work budget is exceeded, restart from a consistent checkpoint and account for retries.

**Fallback.** Preserve original states where equivalence fails. Compare with a full recomputation immediately before, at, and after activation. Include an isolated cycle, a forced contradiction, and a query for an unreachable label.
