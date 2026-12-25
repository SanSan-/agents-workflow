# Merge smaller collections first and account for duplicates

Use this for bottom-up aggregation when each parent needs a combined dictionary and each child dictionary can be consumed.

## Reuse the larger accumulator

Copying all descendants at each parent on a chain visits `1 + 2 + … + n` entries for distinct keys. Instead, transfer ownership of one dictionary and insert only keys from smaller dictionaries.

```python
def merge_counts(left, right):
    if len(left) < len(right):
        left, right = right, left
    for key, count in right.items():
        left[key] = left.get(key, 0) + count
    return left
```

For `{a: 2, b: 1}` and `{a: 3}`, the result is `{a: 5, b: 1}`. Caller and callee must agree that the dictionaries are distinct and no longer needed as independent snapshots. Save a child's requested scalar answer before merging. Release consumed references.

## Prove a bound when keys overlap

For disjoint keys the destination has at least twice the size of the smaller dictionary after the merge. With duplicates this argument can fail. Merging two copies of `{a: 1}` leaves one key.

Instead, define the mass of a dictionary as the number of original input records it represents. Assume child record sets are disjoint, counts are positive and no records disappear. The number of visited keys is the smaller **distinct-key count**. It is at most the smaller **mass**, even when the dictionary with fewer keys represents more records. Charge one visit to each of that many different records on the smaller-mass side. The mass of their new component at least doubles.

Each of `n` records can be charged at most `floor(log₂ n)` times. With iteration proportional to live entries and expected amortized constant-time hash updates, total work is `O(n log(n + 1))` including setup. Ordered maps with logarithmic insertions give `O(n log²(n + 1))`. Live entries require `O(n)` space if consumed maps are released and capacity stays proportional to size. Add traversal storage and output. Check the cost of scanning an oversized hash table.

**Fallback.** Do not swap inputs when the merge is order-sensitive. For persistent results, shared descendants, deletes, or overlapping records, prove a separate bound or use a [different range representation](range-queries.md). Compare chains, stars, balanced trees and all-equal keys with a rebuilt map at every node.

The [USACO Guide on small-to-large merging](https://usaco.guide/plat/merging) gives the basic size argument.
