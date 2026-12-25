# Turn small reduced costs into cyclic buckets

Use this when a consistent estimate can turn weighted transitions into a narrow band of integer priorities, or feasibility tests are expensive.

## Prove the transformation

For a fixed potential `h`, transform every edge to `w'(u,v) = w(u,v) + h(v) − h(u)`. Intermediate potentials cancel. All paths from the same source to the same target change by `h(target) − h(source)`. With different goals, ensure equal goal potentials or compare recovered original costs before selecting a winner.

For unit moves that decrease, preserve, or increase an estimate by one, reduced weights become 0, 1, or 2. This permits three buckets when the condition holds for **every** legal transition.

```text
for each confirmed state at distance d:
    for edge with reduced weight w:
        next_distance = d + w
        enqueue proposal in buckets[next_distance mod (K + 1)]
        retain its absolute distance
```

## Bound the queue

If all reduced weights are integers in `[0,K]`, newly generated priorities are in `[d,d+K]`. Drain the current bucket including new zero-cost arrivals. Keep absolute distances and reject stale entries. Stop when the pending count is zero.

With one source, a shortest simple path uses at most `V − 1` edges. Scanning distances and processing edges takes `O(V + E + KV)` time with constant-time bucket operations. Allow `O(V + E + K)` space for labels, delayed entries, and buckets. Count feasibility costs separately.

## Defer expensive checks safely

Queue an unverified edge proposal only from a confirmed state. Validate it before finalizing a destination or pruning competing paths. A forbidden cost-3 proposal must leave a valid cost-5 proposal available. Keep the source state needed to validate the edge.

**Fallback.** A large `K` can make empty bucket scans expensive. Use a heap with nonnegative weights. If any reduced weight can be negative, revisit the potential. Compare original path costs against a small exact solver, including wraparound, a zero-cost cycle, and a rejected first proposal.
