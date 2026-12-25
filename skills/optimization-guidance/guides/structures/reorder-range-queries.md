# Choose a sweep or moving window for offline ranges

Use this when the data is static, all ranges are known and answers may be computed out of request order. Carry an original position for each answer. Use half-open intervals `[left,right)` throughout this example.

## Try a single moving boundary first

For distinct values, process queries by increasing right endpoint. When adding position `i`, remove the marker at the previous occurrence of its value and mark `i`. Every value in the processed prefix has exactly one marker at its latest occurrence. A value appears in the query precisely when that marker lies at or beyond `left`.

For `[7,2,7,5]` and right endpoint 3, the markers are at positions 1 and 2. The range `[1,3)` has two distinct values. Removing the old marker at 0 prevents a duplicate in `[0,3)`.

A [Fenwick tree](range-queries.md) supports at most two changes per item and two prefix totals per query. With dense value IDs, this costs `O((n + q) log(n + 1))` plus ordering the requests, with `O(n + d + q)` slots for the tree, `d` last positions and the requests. Sorting requests costs `O(q log(q + 1))` or bucket them by endpoint in `O(n + q)` time and storage. Include value compression if needed.

## Move both boundaries when a merge is expensive

For the number of equal unordered pairs, inserting a value adds its old frequency. Deleting it subtracts its remaining frequency. [Mo's algorithm](https://cp-algorithms.com/data_structures/sqrt_decomposition.html) orders requests by a block of the left endpoint and then by the right endpoint. Alternate direction to avoid some long resets.

```python
def equal_pairs_in_ranges(values, ranges, domain, block):
    freq = [0] * domain
    out = [0] * len(ranges)
    left = right = count = 0

    def change(index, delta):
        nonlocal count
        key = values[index]
        if delta == 1:
            count += freq[key]
        freq[key] += delta
        if delta == -1:
            count -= freq[key]

    def order(i):
        lo, hi = ranges[i]
        group = lo // block
        return group, hi if group % 2 == 0 else -hi

    for i in sorted(range(len(ranges)), key=order):
        lo, hi = ranges[i]
        while left > lo:
            left -= 1
            change(left, 1)
        while right < hi:
            change(right, 1)
            right += 1
        while left < lo:
            change(left, -1)
            left += 1
        while right > hi:
            right -= 1
            change(right, -1)
        out[i] = count
    return out
```

Require valid ranges, a positive block size and values in `[0,domain)`. Expand before shrinking so a disjoint next range never removes an absent item. Three equal entries give three pairs. Removing one subtracts two.

For `n,q > 0` and block length `1 ≤ B ≤ n`, the right boundary travels `O(n)` per occupied block including resets. The left boundary travels `O(qB + n)` including forward jumps. With constant-time changes the total is `O(d + q log(q + 1) + n²/B + qB + n)`. Balance the movement terms with `B` near `n/√q`, clamped to the valid range. Frequency storage, sorted indices and answers take `O(d + q)` extra slots. For `q` near `n` this gives the familiar square-root block length.

**Fallback.** For a sum choose prefixes instead. Updates or requests that depend on previous answers invalidate this ordering. Check empty ranges, disjoint jumps, ties, repeated requests, and reversed input order against direct counting.
