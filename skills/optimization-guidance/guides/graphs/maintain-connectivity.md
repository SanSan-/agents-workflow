# Maintain components as edges arrive

Use disjoint sets for insert-only connectivity, parity constraints, or a traversal that can undo recent merges.

## Keep component metadata consistent

Initialize one representative and a size of one per vertex. Use an iterative find with path shortening. Attach the smaller component to the larger.

```python
def find(parent, u):
    while parent[u] != u:
        parent[u] = parent[parent[u]]
        u = parent[u]
    return u

def union(parent, size, u, v):
    u, v = find(parent, u), find(parent, v)
    if u == v:
        return False
    if size[u] < size[v]:
        u, v = v, u
    parent[v] = u
    size[u] += size[v]
    return True
```

Decrement the component count only after a successful merge. A representative need not be the minimum member. Maintain that aggregate separately. Copy every metadata array when forking state.

Keep the contract of the local merge operation when adding component data. For a boolean union, return whether a merge occurred and read the aggregate from the resulting root separately. A duplicate edge must leave both the sizes and the aggregate unchanged.

The standard amortized bound for path halving with union by size is `O(n + m α(n))` for `m` operations on `n` items. Initialization costs `O(n)` and the inverse Ackermann factor describes a sequence of operations. Parent and size arrays take `O(n)` space.

## Check what a failed merge means

For parity constraints, two existing members may already satisfy a relation. Compare their implied parity before reporting a contradiction. A compatibility result and a merge result answer different questions.

**Rollback.** Disable compression unless every change is logged. With union by size alone, a vertex gains depth only when its component at least doubles, giving `O(log n)` find time. Save changed fields and the old component count for each active merge.

**Fallback.** Arbitrary deletions require a different method or an offline order with rollback. For a complete weighted graph, compare edge sorting plus disjoint sets with growing a spanning tree one vertex at a time using on-demand edge weights. Explicit edge storage alone can be quadratic.

**Verify** duplicate edges, an odd cycle, independent copies, and a rollback that must restore component sizes.
