# Choose a range index from the update contract

Use this to select a prefix array, sparse table, Fenwick tree, segment tree, or block decomposition.

## Match the algebra to the operations

| Contract | Recommended starting point | Time and space |
| --- | --- | --- |
| Static sum or XOR | Cancel the prefix before the left endpoint | Linear build and storage, constant query |
| Static associative, idempotent aggregate such as minimum | Sparse table with overlapping power-of-two blocks | `O(n log n)` preprocessing and slots across levels. Two overlapping blocks answer in constant time because duplicates do not change the result. |
| Point deltas and prefix sums | Fenwick tree | Linear storage, linear build by propagating partial totals once, `O(log n)` per operation. For one-based index `i`, add `i & -i` on updates and subtract it on prefix queries |
| Point assignment and associative range merge | Segment tree | Linear nodes and build time. A query visits at most two boundary paths and their siblings, `O(log n)` for constant merges. |
| Range writes with composable tags | Lazy segment tree | `O(log n)` per range operation for constant-time merges and tags that compose and update a whole node summary in constant time. Include one tag per node. |
| Cheap whole blocks and simple edge scans | Blocks of length `b` | At most two partial edges plus `n/b` blocks, `O(b + n/b)` time and `O(1 + n/b)` summaries. Price rebuilding a changed block separately. |

For static queries whose answers are expensive to merge, [compare an endpoint sweep with Mo's algorithm](reorder-range-queries.md). Require the ability to restore the caller's answer order.

## Make update semantics explicit

For range addition and range sum, maintain the total of each covered node immediately.

```text
apply(node, delta):
    node.sum += delta * node.length
    node.pending_add += delta
```

Push the tag to both children before descending, clear it, and pull the parent after changing children. An assignment supersedes earlier additions. Adding after assignment changes the assigned value. Preserve operation order for noncommutative merges.

**DON'T** lower a value in a prefix-maximum Fenwick tree that only propagates improvements. Replacing 9 with 2 leaves ancestors at 9. Use a recomputable tree if decreases are legal.

## Fallback and verification

Expose the project's boundary convention and hide internal offsets. Specialize a prefix-only API when all callers have a fixed left endpoint. Choose a neutral maximum valid for negative data. If requests can be reordered, compare an offline sweep and restore original positions.

Test first and last leaves, full coverage followed by one child query, assignment before and after addition, and empty ranges where allowed.

## Check for double counting with a range product

For `[2,3,5]` an overlapping sparse table combines `2 × 3` and `3 × 5` to give `90`. The product is `30`. An inverse prefix product requires invertible factors. Zero or a non-unit modulo a composite number can break it.

For fixed data with an associative operation and no convenient inverse, compare a disjoint sparse table. At each level split aligned blocks into halves. Store suffixes of the left half and prefixes of the right half in input order. For distinct inclusive endpoints `l,r`, the highest set bit of `l XOR r` identifies the split separating them within the same block. Combine the two disjoint pieces in order. Return the element for a singleton. Handle a partial last block without reading padding.

Each level visits at most `n` items. Construction and storage cost `O(n log(n + 1))`. A query takes constant time for machine-word bit selection and a constant-cost merge. Include operand sizes for growing products. If updates occur between queries, one change can invalidate a linear number of summaries. Prefer a recomputable tree under frequent point assignments. [Check all small ranges](../../tests/test_algorithms.py), including zeros, duplicate factors and noncommutative concatenation.
