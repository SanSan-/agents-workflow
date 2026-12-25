# Fold tree states in a supplied parent order

Use this when parent indices already give a traversal order or two related states can share one child merge.

## Skip an unnecessary traversal

If root 0 is the only root and `parent[v] < v` for every other vertex, descending indices visit every child before its parent. Each edge separates `s` vertices on one side and `n − s` on the other. Every cross pair uses that edge once.

```python
def sum_distances(parent, edge_weight):
    n = len(parent)
    size = [1] * n
    total = 0
    for v in range(n - 1, 0, -1):
        total += edge_weight[v] * size[v] * (n - size[v])
        size[parent[v]] += size[v]
    return total
```

This takes `n − 1` updates and an `n`-element size array. For restricted pairs count eligible endpoints separately on both sides of each cut.

For a dictionary of subtree frequencies, [merge smaller collections first](../structures/merge-smaller-collections.md). Check ownership of the child maps and the proof for duplicates.

## Merge related states together

For independent sets, group counts by total weight modulo a positive `k`. Track separate counts with the subtree root excluded or included. Before processing any children, initialize every vertex with the empty choice at residue zero and the selected choice at its normalized weight. Combine parent residue `i` and child residue `j` into `r = (i + j) mod k`.

```text
nextExcluded[r] += excluded[i] * (childExcluded[j] + childIncluded[j])
nextIncluded[r] += included[i] * childExcluded[j]
```

The selected parent forbids a selected child. Use cleared scratch arrays for both outputs before swapping buffers. Updating in place can count the same child twice.

Initialization costs `O(nk)` and each edge joins at most `k²` residue pairs, giving `O(nk + (n − 1)k²)` arithmetic operations. Keeping every table takes `O(nk)` counters plus `O(k)` reusable scratch. The weight modulus `k` does not bound the counts. For exact counts, include their growing bit lengths. If the caller supplies a separate count modulus, bound products before reducing them.

**Fallback.** For arbitrary numbering, compute a valid postorder. On a deep chain prefer an explicit stack when call depth is limited. For common ancestor queries without presence guarantees, track both targets. A single found node cannot establish membership of the other.

**Verify** a singleton, a chain, a star, a shuffled numbering, and a parent and child that cannot both be selected.
