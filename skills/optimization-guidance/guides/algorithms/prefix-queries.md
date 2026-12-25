# Answer repeated range queries with prefix summaries

Use this for immutable totals, signed subarray conditions, weighted intervals, or updates that can all precede reads.

## Start with half-open intervals

Set `P[0] = 0` and `P[i+1] = P[i] + a[i]`. The sum on `[l,r)` is `P[r] − P[l]`. A prefix maximum cannot recover an arbitrary range maximum by subtraction.

If weights start at one inside every query, expand the local weight `i − l + 1`. Precompute `W[i+1] = W[i] + i × a[i]` with `W[0] = 0`.

```python
def weighted_sum(prefix, weighted, left, right):
    return (weighted[right] - weighted[left]
            + (1 - left) * (prefix[right] - prefix[left]))
```

Both arrays take `O(n)` time and space to build. Each answer uses four reads and fixed arithmetic, so `q` queries cost `O(n + q)` in total.

## Choose what to store per prefix

```python
def count_subarrays(values, target):
    freq = {0: 1}
    total = count = 0
    for value in values:
        total += value
        count += freq.get(total - target, 0)
        freq[total] = freq.get(total, 0) + 1
    return count
```

Look up earlier prefixes before inserting the current one. Otherwise a zero target counts an empty interval at every step. This takes expected `O(n)` time and up to `n + 1` keys. Store earliest positions for longest intervals and latest positions for shortest positive lengths.

## Reverse the operation for bulk updates

For an addition on `[l,r)`, record `+delta` at `l` and `−delta` at `r`. Allocate a sentinel at `n`. One final scan reconstructs the values in `O(n + u)` time for `u` updates with `O(n)` space. For interleaved reads and writes, [choose a dynamic structure](../structures/range-queries.md).

**Verify** a full range, a singleton, a zero-length range if valid, repeated prefixes, and mixed signs.
