# Prune a search without losing valid answers

Use this for backtracking, exponential subset search, memoized failures, or a search that should adapt when branching grows.

## Prove each rejection

For maximization, prune when an admissible upper bound cannot beat a feasible result. Retain ties if the caller wants every optimum. Try the variable with the fewest legal continuations when computing that order costs less than the avoided branching. Restore mutated state on every return path.

For a fixed input, position, and remaining pattern, suppose a completed search proves failure with only obstacles `blocked` forbidden. If adding obstacles can only remove legal moves, reuse that failure for any superset.

```python
def still_blocked(required, occupied):
    return required & ~occupied == 0
```

For multiple machine words the condition must hold for every word. **DON'T** cache by position and depth alone when two paths can occupy different cells. A timeout or node budget means the answer is unresolved. If the fast search exhausts its budget, restart the incomplete branch from a consistent snapshot using the full method.

## Split independent choices

For exact subset sum with `n` elements, split the inputs in half. Generate subset sums by extending each previous sum once. Store one side and look for the complement of each sum on the other.

Let `H = 2^ceil(n/2)`. With expected constant-time hashing, work and peak storage are `O(H)`. Sorting one side and binary-searching complements takes `O(H log H)` time. Keep frequencies when counting, or witnesses when reconstructing. A constraint spanning both halves may require more state than a sum.

## Fallback and verification

If rejection keys almost never repeat, use direct search or enable caching only after branching grows. A search of depth `d` and branching factor `b > 1` can still visit `O(b^d)` nodes. Add per-node work, depth, and retained failure entries separately.

Check small exhaustive instances, one blocked route beside a valid one, a cache hit after an extra obstacle, and a cache miss after an obstacle is removed.
