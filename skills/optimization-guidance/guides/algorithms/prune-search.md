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

## Keep the causes of a failed branch

For a simple path, first [test the remaining suffix without occupancy restrictions](filter-path-suffixes.md). At a vertex `v` let `V` be the occupied prefix **before** marking `v`. Build a sufficient set `B ⊆ V` of blockers only after every legal alternative has failed.

| Why a move failed | What this branch contributes to B |
| --- | --- |
| Wrong label, missing edge or unreachable suffix even with revisits | Nothing. The rejection holds for every prefix. |
| The next vertex is occupied | That vertex. Removing it from the prefix may reopen the move. |
| An exact child search failed | The child's sufficient blockers, including those from a validated cache hit. |
| The child stopped at a budget or deadline | No proof. Propagate the unresolved result until the branch is decided. |

Union the requirements of **all** failed choices and remove `v`. Every visit to `v` marks it before testing children. For any later prefix containing that union, each choice still has its own reason for failing. Induction from dead ends establishes the rule. With two alternatives blocked by `x` and `y` respectively, `{x, y}` suffices. Their empty intersection would wrongly reject a prefix containing only `x`.

Reuse a record only for the same input version, direction, remaining pattern, vertex and other state affecting legality. Empty `B` then proves unconditional failure for that key. If extra occupied vertices can unlock moves, the subset test is unsound. Use exact state equality or recompute.

Eviction can cost recomputation. It must never expose a different key's proof. [Test blocked alternatives and reuse](../../tests/test_search_strategies.py) with one obstacle added and one removed.

## Separate the number of calls from the work per call

Count visits including misses, retries and work after eviction. Give the growth claim its own guide ID even in prose outside the cost table. For example, assume fixed-size keys, bounded degree and one record checked per call.

- Mask operations (`prune-search`) take `O(w)` per call for `w` words per set, or `O(qw)` over `q` calls.
- Search growth (`prune-search`) can still be exponential when no prefix can be rejected or merged, since a full binary traversal through `d` decisions visits `2^(d + 1) − 1` nodes. Depth-first search keeps one active path. Count retained records separately.

A lookup limit and a retention limit have different effects. Suppose `q` calls generate `u` distinct records. A lookup inspects at most `h` of them. Each record and each active frame owns a `w`-word mask with constant metadata, where `w ≥ 1`. Assume at most `d + 1` simultaneous frames, constant overhead per insertion and storage that grows on demand.

| Case and guide | Bound | Reason |
|---|---|---|
| Inspect a limited number · `prune-search` | `O(q(h + 1)w)` work | Each call builds a mask and checks at most `h` masks, even if more are stored |
| Evict at capacity `c` · `prune-search` | `O((min(c, u) + d + 1)w)` peak words | At most `c` records coexist with the active path |
| Retain all distinct records · `prune-search` | `Θ(uw)` retained words | Every distinct record remains live regardless of the lookup limit |
| Include the active path without eviction · `prune-search` | `O((u + d + 1)w)` peak words | The live records and frames may overlap |

If you specialize a bound, put the result beside the general case. For example, suppose a full binary traversal to depth `d` records one distinct mask at every node. Keep `h` fixed.

- Fixed capacity (`prune-search`) leaves `Θ((d + 1)w)` peak words for the stack and the bounded table, since the stack reaches depth `d`.
- No eviction (`prune-search`) takes `Θ(2^d w)` peak words because all distinct masks survive even with one record inspected per lookup.

For a capped table, include visits repeated after eviction in `q`. If uninspected duplicate records can be inserted, count stored copies rather than distinct keys.

This counts the work of that traversal. To justify merging states, prove that the discarded history cannot change a continuation. The tree size alone cannot rule out another algorithm.

## Split independent choices

For exact subset sum with `n` elements, split the inputs in half. Generate subset sums by extending each previous sum once. Store one side and look for the complement of each sum on the other.

Let `H = 2^ceil(n/2)`. With expected constant-time hashing, work and peak storage are `O(H)`. Sorting one side and binary-searching complements takes `O(H log H)` time. Keep frequencies when counting, or witnesses when reconstructing. A constraint spanning both halves may require more state than a sum.

## Fallback and verification

If rejection keys almost never repeat, use direct search or enable caching only after branching grows. For a fixed branching limit `b > 1`, one exhaustive traversal (`prune-search`) visits at most `1 + b + … + b^d` nodes through depth `d`. Combine its cost with any earlier attempt and count retained entries that stay live during the retry.

Check small exhaustive instances, one blocked route beside a valid one, a cache hit after an extra obstacle, and a cache miss after an obstacle is removed.
