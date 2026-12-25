# Find an order statistic and its prefix sum in one descent

Use this for the total of the smallest or largest k items, including duplicates and changing multiplicities.

## Store counts and sums together

Compress values into ordered ranks. For each block maintain the number of items and their sum. Keep total count and total sum current on every update. The nonnegative counts make their prefix monotone even if values are negative.

For a one-based Fenwick array with `d > 0` ranks, keep a zero-based array of distinct values. This procedure assumes `1 ≤ k ≤ total`.

```text
pos = 0
sum = 0
step = highest power of two at most d
while step > 0:
    next = pos + step
    if next <= d and countTree[next] < k:
        k -= countTree[next]
        sum += sumTree[next]
        pos = next
    step = floor(step / 2)
return sum + k * values[pos]
```

The accepted blocks lie strictly before the desired rank. The remaining `k` counts only the copies needed from that rank. Return zero for a request for zero items. Use the project's documented behavior for out-of-range ranks.

For `[2,2,2,9]`, the first two sum to 4. The last two sum to `15 − 4 = 11`. Compute the largest `k` as `totalSum − smallest(total − k)`. For a fixed universe, derive outside counts and sums by subtracting inside from total.

## Compare the alternatives

Each step removes one binary digit, so a descent or point update takes `O(log(d + 1))` time. Separate binary search with a prefix query at every step adds another logarithm. A 32-bit count and a 64-bit sum use `12(d + 1)` payload bytes.

A static table by prefix and rank can replace updates with two reads, at `12(n + 1)d` bytes. For `n = 100,000` and `d = 1,000` this is 1,200,012,000 bytes before overhead. Include preparation and any rank search. For a static budget query consider a [weighted wavelet matrix](budget-queries.md).

**Verify** duplicate cutoffs, `k = 0`, `k = total`, deletion of the last copy, and ranks inserted after compression.
