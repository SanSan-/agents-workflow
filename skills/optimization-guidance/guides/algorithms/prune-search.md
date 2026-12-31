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
- Search growth (`prune-search`) can still be exponential when no prefix can be rejected or merged, since a full binary traversal through `d` decisions visits `2^(d + 1) − 1` nodes. Count the active path and retained records separately.

### Label assumptions where they are used

Let `q` count visits, `u` distinct records, `h` the inspection limit, `c` the retention limit and `d` the maximum depth. A mask takes `w ≥ 1` words. Assume storage grows on demand. Keep a cost assumption in the labeled row it supports, even if the assumption is verbal. Use only the cases relevant to the request.

| Assumption and guide | Cost or bound | Condition |
| --- | --- | --- |
| Insert or evict · `prune-search` | `O(1)` bookkeeping plus `O(w)` to copy a mask on insertion | A fixed-size key and direct access to the slot and eviction victim. Charge a scan separately if finding the victim requires one |
| Visit without the journal · `prune-search` | Average time `t`, with `t = Θ(1)` only under bounded work per visit on average | Check branch generation, transition, undo and terminal test before simplifying |
| At most one insert per visit · `prune-search` | `u ≤ q` for a journal that starts empty | Distinct records cannot outnumber insertions |
| Inspect one record without eviction · `prune-search` | Even at `h = 1`, retained space is `Θ(uw)` | Limiting inspection leaves every distinct record live if each is stored once |
| Active frames · `prune-search` | `O((d + 1)w)` words | Depth-first traversal with one mask and fixed metadata per frame, including the root |

### State when a lookup runs

Let `z` be the number of lookups in the attempt. State the trigger, frequency and total lookup work in the same labeled row. This also applies to a frequency you infer from ambiguous wording. Define symbols in the introduction and put the assumption itself in the table.

| Lookup schedule and guide | Count and work | Why |
| --- | --- | --- |
| On every visit · `prune-search` | `z = q` and `O(q(1 + hw))` | Each visited node checks a fixed-size key and scans at most `h` masks |
| Only at the start · `prune-search` | `z = 1` and `O(1 + hw)` | Only the initial state is checked |
| Only at selected nodes · `prune-search` | `0 ≤ z ≤ q` and `O(z(1 + hw))` | Count the visits that actually check the journal |
| Retry without lookups · `prune-search` | `z = 0` and zero lookup work | The retry ignores the journal, which may still occupy memory |

Use only the relevant schedule. Include mask construction, insertion and active frames separately. Charge extra insertions and stored copies if duplicates are possible.

| Case and guide | Bound | Reason |
|---|---|---|
| Inspect a limited number · `prune-search` | `O(q(h + 1)w)` work | With a lookup on each visit, each call builds a mask and checks at most `h` masks, even if more are stored |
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

Let `H = 2^ceil(n/2)`. Hashing (`prune-search`) takes `O(H)` expected time and `O(H)` peak storage under the usual constant expected lookup and insertion assumptions. Sorting one side and binary-searching complements (`prune-search`) takes `O(H log H)` time and `O(H)` peak storage with in-place sorting. Keep frequencies when counting, or witnesses when reconstructing. A constraint spanning both halves may require more state than a sum.

## Fallback and verification

If rejection keys almost never repeat, use direct search or enable caching only after branching grows.

### Count the root and the retry

Suppose an attempt stops after `v` visits. The retry starts at the root, ignoring all cached results. Let `P` be the first peak, `R` the retry peak without the previous journal, and `J` the previous journal's size at handoff. Include shared data in each peak and only the extra journal in `J`. Assume the earlier stack has unwound.

| Traversal and guide | Bound | Why |
| --- | --- | --- |
| Full tree · `prune-search` | `N(d) = (b^(d + 1) − 1) / (b − 1)` visits for `b > 1` | Sum the level sizes from one root through depth `d` inclusive |
| Single chain · `prune-search` | `N(d) = d + 1` visits for `b = 1` | Count the root even at depth zero |
| Both attempts · `prune-search` | `v + N(d)` visits with a full retry | Even repeated prefixes are visited again |
| Release before retry · `prune-search` | `max(P, R)` peak words | No journal survives the first attempt |
| Keep the journal · `prune-search` | `max(P, R + J)` peak words | An unused journal still takes space if retained throughout the retry |

These counts are upper bounds if some branches end early. For varying degrees, sum the actual level sizes or products of per-level bounds in the traversal row. Give any separate recurrence or closed form its own [operation and guide](../../SKILL.md#write-one-row-per-case). Multiply each attempt's visits by its own work per visit. Explain the restart in prose without introducing another estimate.

Check small exhaustive instances, one blocked route beside a valid one, a cache hit after an extra obstacle, and a cache miss after an obstacle is removed.
