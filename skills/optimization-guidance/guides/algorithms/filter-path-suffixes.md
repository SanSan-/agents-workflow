# Filter paths by backward reachability before exact search

Use this when a graph or grid must spell a sequence and legality also depends on the path so far. A local transition can be valid even though no continuation reaches the end. Repeated visits to that dead end can dominate the search.

## Separate shared work from path history

Let a nonempty pattern `p` of length `L` label a path of `L` vertices, one symbol per vertex. Handle the empty pattern according to the contract. Suppose the exact path must visit each vertex at most once.

1. Group vertex IDs by label as the graph is read. Reject a pattern requiring more occurrences of a label than the graph contains. This frequency check relies on the no-reuse rule.
2. For existence on an undirected graph with reversible constraints, consider starting from the rarer endpoint. Preserve the original orientation if the caller needs the first witness in a specific order. On directed graphs reversing the pattern also requires reversing edges and any direction-dependent constraints.
3. For `L > 1`, skip a start with no move matching the second symbol. Reuse direction masks on a fixed small alphabet if many patterns share the graph. Price the mask construction. Endpoints and short fragments can pass even when the complete path fails.

## Build a necessary condition for every suffix

Temporarily allow repeated vertices. For each symbol `c` let `M[c]` be the vertices with that label. Let `pred(S)` contain vertices with an outgoing edge into `S`. Use the pattern and edges in the chosen traversal direction.

```text
R[L - 1] = M[p[L - 1]]
if R[L - 1] is empty: reject
for i from L - 2 down to 0:
    R[i] = M[p[i]] intersect pred(R[i + 1])
    if R[i] is empty: reject
```

The final symbol requires just a matching vertex. A walk matching a longer suffix starts with a matching vertex and one edge into the next suffix. This proves the recurrence by induction. Every simple path is such a walk, so an empty layer rules out the pattern. A missing start in `R[0]` rules out that start. A missing neighbor in `R[i + 1]` rules out that move for **every** visited set.

For a four-vertex chain `A—B—X—A`, consider `ABA`. Number the vertices from zero. The layers from last to first are `{0, 3}`, `{1}`, `{0}`. The walk `0 → 1 → 0` reuses vertex 0. The other A has no edge to B. All layers survive, yet no simple path exists. Change the chain to `A—B—A—X` and `0 → 1 → 2` works. During exact search intersect the next layer with legal neighbors and exclude occupied vertices. [Cache a failure](prune-search.md#keep-the-causes-of-a-failed-branch) only under sufficient conditions.

If revisits are allowed and the layer state captures every other constraint, nonempty `R[0]` already settles existence. If two suffixes share endpoints but differ in deadlines, costs or resources, check what the relaxed state actually proves before using it.

## Defer the layers until branching justifies them

When most paths succeed quickly, try a bounded depth-first search first. Count a defined unit such as nonterminal node expansions. Set one budget for the whole pattern across starts. At a terminal vertex check success before consuming another expansion. The budget controls when to switch algorithms.

| Outcome | Required action |
| --- | --- |
| Found a valid witness | Restore any temporary marks and return the result |
| Exhausted every move from this start | Restore marks and continue with the next start |
| Stopped with an unexplored move | Propagate an unresolved result, restore marks and retry the current start and all unexamined starts with the complete method |

```text
for each eligible start at index k:
    outcome = bounded_search(start, shared_budget)
    if outcome is success: return true
    if outcome is unresolved:
        build shared label masks once for this graph version
        build suffix layers for this pattern and direction
        if any layer is empty: return false
        reset pattern-specific failure records
        return exact_search(starts from k onward, layers)
return false
```

Try `ABC` on the chain `A—B—C—A—B` with a budget of zero. Scan starts from left to right. Both A vertices have a B neighbor, but only the first can reach C through B. Resuming at the second A would lose the sole valid route. Skip a start only after proving it cannot succeed. An interrupted call may still contain a valid sibling. If the external deadline also stops the fallback, follow the caller's policy for an unresolved answer.

Keep immutable label data for the graph version, layers for the oriented pattern, and occupancy for one search branch. Invalidate affected data on graph changes. A workspace can keep its capacity between patterns if every layer read was overwritten on the current attempt. An empty layer must stop the search before stale rows can be read. Lazy computation saves allocation only when storage is also allocated lazily.

## Price the complete path

For a graph of `n` vertices and `e` edges, fixed alphabet and constant degree bound `Δ`, reading and grouping cost `O(n + e)` time and storage. Count `O(L)` for reading the pattern and its counts. For `f` starts and an expansion budget `K` the first search costs `O(f + ΔK)` time with an occupancy set and `O(L)` stack frames.

- **Layers.** Scanning adjacency lists for each of `y ≤ L` built layers costs `O(y(n + e))`. For a regular grid with `b` words per layer, [shift the frontier in both directions](pack-reachability.md#move-a-grid-frontier-across-word-boundaries). This costs `O(yb)` after label masks are ready. Building masks for `σ` labels takes `O(n + σb)` once per graph version that needs them. Creating a zeroed `L × b` buffer costs `O(Lb)` even when the first layer fails.
- **Exact search.** With constant-time membership, `Q` calls inspect up to `ΔQ` moves. On a four-neighbor grid without immediate returns, each start has at most four first steps and three choices thereafter, so `Q = O(f · 3^(L−1))`. If each call checks or combines `b` words of failure evidence, add `O(bQ)` at bounded degree.
- **Delivery.** Return one Boolean in constant time or copy `L` vertex IDs for a witness. Include all requested witnesses if the caller needs enumeration. A Boolean success cannot end that search.

**Total for a grid.** For one pattern using fresh buffers, bounded degree, fixed alphabet and no failure cache, the fallback case takes `O(n + L + f + K + Lb + Q)` time including input, building the masks, initializing layers and outputting at most one path. Peak storage is `O(n + L + Lb)` for the grid, search path and retained layers. Two rows cost `O(b)` when only testing walk existence. Backtracking reads multiple depths, so discarding rows requires a reconstruction plan. Count any failure cache separately.

### Count builds and checks separately

Suppose requests arrive in version order, each graph has a reliable version ID and the current graph stays resident. Graph preparation (`filter-path-suffixes`) runs once per version because later requests reuse its adjacency lists. Version validation (`filter-path-suffixes`) runs once per request because even a hit must identify the graph. A pattern change can invalidate the suffix layers while leaving the graph intact.

For `v` versions and `q` requests, preparation (`filter-path-suffixes`) costs `vB` if each build costs `B`. Validation (`filter-path-suffixes`) costs `qH` if each check costs `H`. With eviction or out-of-order requests, charge actual builds including reloads. For example, a cache holding only the latest graph (`filter-path-suffixes`) builds three times for versions A, B, A despite there being only two distinct versions.

Suppose each graph takes `G` words, its suffix layers take `L` words, and the same `W` words of scratch space stay live. For equally sized versions, count what coexists at the instant of replacement.

| Case and guide | Peak live words | Reason |
|---|---|---|
| Release before rebuilding · `filter-path-suffixes` | `G + L + W` | The old graph and layers have no remaining readers |
| Keep both until publication · `filter-path-suffixes` | `2(G + L) + W` | Both complete versions coexist with one workspace |
| Replace only the layers · `filter-path-suffixes` | `G + 2L + W` | The old and new layers share one graph until publication |

Count the initial search for each pattern and fallback work only on interrupted patterns. Account for revisiting the interrupted start. Measure the fallback fraction and its conditional work against direct search and always building layers. A length-based budget is a tuning parameter. Check easy positives, an early empty layer, an all-layers-survive failure and a valid route discovered on retry.

### Count retained states separately

Two prefixes can reach the same vertex at the same depth but leave different vertices free. A key containing only the vertex and depth can therefore reuse a failure on a valid route. For a fixed graph and pattern, include the occupied set unless a smaller key is proved sufficient.

Consider `d` consecutive forks. At each fork choose one of two fresh vertices with the required label. Both lead to the next junction. Enumerate all prefixes up to the last junction.

Search (`filter-path-suffixes`) reaches the last junction through `2^d` prefixes because the choices are independent. Memoization (`filter-path-suffixes`) retains `2^d` distinct keys there if it records every occupied set, since the chosen vertex at each fork identifies that choice.

Cache storage (`filter-path-suffixes`) adds `Θ(c(b + 1))` words at peak for `c` simultaneously live entries with `b` words per set and constant metadata per entry. Count the other live buffers at that point too. Visits can outnumber keys when different orders reach the same set. A bounded cache can evict entries and repeat work. Report the visit count and the retained keys under their own labels even in a short paragraph.

For the final junction above, suppose the table stores only those final keys, with one status word per key. Exclude allocator overhead. Assume a full traversal and a cache that fills before replacing any entry.

| Case and guide | Retained words | Reason |
|---|---|---|
| Keep every final key · `filter-path-suffixes` | `2^d(b + 1)` | All distinct sets coexist even after the recursion unwinds |
| Keep at most `m` final keys · `filter-path-suffixes` | `min(m, 2^d)(b + 1)` | Each live entry pays for one full set and its status |

Include the cost of a rejected alternative in the comparison, even in a short answer. For example, for the forks above with no merging of occupied sets, write these as separate claims.

- Traversal (`filter-path-suffixes`) can take exponential time because every sequence of choices reaches the last junction.
- Storing every set (`filter-path-suffixes`) can require exponential space because each sequence leaves a different set occupied.

The second claim concerns a different algorithm. A label on traversal alone leaves its storage trade-off unclear.

If storage is reserved up front, charge the allocated capacity. Derive the number of different sets again when two orders can reach the same set.

**Verify** [the search against enumeration](../../tests/test_search_strategies.py) with zero, intermediate and ample budgets. Check a later sibling, a later start, directed edges and state restoration between calls.
