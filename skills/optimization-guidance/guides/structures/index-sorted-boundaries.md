# Narrow repeated upper bounds in sorted data

Use this when many thresholds probe the same sorted keys. For example, a pricing rule can ask how many cumulative charges fit each limit. A dynamic program can expose a sorted sequence of [differences](../algorithms/search-penalties.md#look-for-ordered-differences-within-a-pass) without storing the sequence.

## Start with the exact rank

For nondecreasing keys `V[0..m)`, define `rank(x)` as the number of keys at most `x`. The answer is the **first position with key greater than x**, or `m`. Equality advances the lower bound, including through a run of duplicates. For a lower bound reverse the equality choice in every test.

Start with [ordinary binary search](../algorithms/search-boundaries.md) if there are few probes. If thresholds arrive in sorted order, a cursor walks the keys at most once in `O(m + q)` time for `q` probes and constant scratch. Include sorting and restoring answer order if the caller permits reordering. Thresholds chosen from previous answers can move in both directions.

## Reuse only proved limits

For the same key sequence, keep `lo = rank(a)` and `hi = rank(b)` when the outer search proves `a ≤ x ≤ b`. The unknown rank lies in the **closed** interval `[lo, hi]`. Begin with `[0, m]`. After an exact probe update only the endpoint justified by the next threshold range. Keep separate limits per sequence, even when many lists share a threshold.

1. If `lo == hi`, return that position without reading a key.
2. If `lo < hi` and `V[lo] > x`, the upper bound cannot pass `lo`. Return `lo`.
3. If `lo < hi` and `V[hi - 1] ≤ x`, all keys before `hi` qualify. Return `hi`.

These checks are optional. Count the extra reads. When most probes miss both ends, try checking only endpoints that have moved.

An old rank `r` from an unrelated threshold is a hint. Validate `0 ≤ r ≤ m`, `r == 0 or V[r-1] ≤ x` and `r == m or V[r] > x` before returning it. A failed neighbor check still leaves ordinary search available. For `[2, 5, 5, 9]` the rank of 5 is 3, while the rank of 4 is 1. Carrying 3 as a lower limit into that smaller probe loses the answer. Reset the limits for each independent search. Invalidate the index on a change of keys, ordering or version.

## Use high bits to locate a smaller interval

For fixed-width integer keys in `[0, U]`, choose a bucket width `2^s`. Define `bucket(v) = floor(v / 2^s)` and `B = bucket(U) + 1`. Return 0 for an empty list or `x < 0`. Return `m` for `x ≥ U`. In a signed domain use a proven order-preserving mapping with enough width, or stay with ordinary comparisons.

```text
P = zeros(B + 1)
for each key v in sorted order:
    P[bucket(v) + 1] += 1
for j from 1 through B:
    P[j] += P[j - 1]
```

Now `P[j]` counts the keys in earlier buckets and `P[B] = m`. For `j = bucket(x)` all earlier buckets qualify, and every later bucket fails. Keys in this bucket occupy `[P[j], P[j+1])`. The **answer** may equal either boundary. Intersect the two proved ranges and compare full keys inside the intersection.

```text
lo = max(lo, P[j])
hi = min(hi, P[j + 1])
while lo < hi:
    mid = lo + floor((hi - lo) / 2)
    if V[mid] <= x:
        lo = mid + 1
    else:
        hi = mid
return lo
```

A reversed intersection exposes a broken invariant. Check the sequence, version and bounds and fall back to a full exact search on valid sorted data. A nonempty intersection alone cannot validate stale limits.

For `V = [2, 5, 5, 9, 17, 19]`, `U = 19` and `s = 2`, the prefix array is `[0, 1, 3, 4, 4, 6]`. Threshold 5 lands in bucket 1. Its two equal keys both qualify, so the result is 3. Threshold 14 falls in an empty bucket and returns 4 without searching. A later threshold 15 in a proved bracket `[4, 6]` can stop at `V[4] = 17`.

## Budget the directory by the number of keys

Choose a maximum of `K ≥ 1` buckets from the byte budget for this list, allowing one extra prefix entry. Let `d = floor(log₂ K)` and `w` be the bit length of `U`, with zero bits for zero. Set `s = max(0, w - d)`. The retained high part fits in at most `d` bits, so `B ≤ 2^d ≤ K`. For `m ≥ 2`, one possible cap is `K = floor(m/2)`. This gives `s = max(0, bitLength(U) - bitLength(m) + 2)`. This cap controls memory. It gives no bound on how many keys share a bucket. Skip a one-bucket directory and guard against full-width shifts and overflow of `B + 1`.

For `m = 511` and `U = 512` the cap is 255, so `s = 3`. Allocate 65 buckets and a sentinel. All 511 values could still lie in a single bucket. If a derived key costs two reads and a subtraction, compute it in a wide type during construction and again only for exact comparisons. Compare this with retaining an extra array of full keys.

## Check the whole workload

- **Build.** Given sorted random-access keys, read `m` keys and accumulate `B` counters in `O(m + B)` time and `O(B + 1)` extra words. Include the cost of producing the sorted order. For lists stored in tree nodes sum their lengths and bucket counts over all indexed nodes. A linear total per level on a balanced tree can still cost `O(n log(n + 1))` across levels.
- **Probe.** With constant-time keys, `r` keys remaining after narrowing take `O(1 + log(r + 1))` time and constant scratch. Use `r = 0` on an early return. One bucket can still leave `r = m`. Include one pair of bounds per active list.
- **Delivery.** Writing `q` fixed-width ranks costs `O(q)` time and a bounded buffer. Add `q` slots if the caller retains the answers.
- **Total.** For a fixed list and `q` streamed ranks, time is `O(m + B + q + Σ log(rᵢ + 1))`. Peak live storage is `O(m + B)` with explicit input and a bounded writer. For virtual keys count their backing data once. Charge each rebuilt version and any overlapping old directory.

If only broad intervals justify a directory lookup, test `hi - lo` **before** reading the directory. A list shorter than this threshold can never use an index. Skip its build entirely. Measure the threshold, since two extra table reads can cost more than finishing a small binary search.

[Compare the build with saved work](../design/compare-costs.md#work-out-the-crossover) on the lists that receive enough wide probes. Measure endpoint hits, residual widths, exact key reads and full elapsed time for plain search, endpoint checks alone and the directory. A fixed-stride sample bounds the final block length but still needs a search over samples. A value directory uses direct addressing but depends on the key distribution.

**Verify** [the rank and comparison counts](../../tests/test_search_strategies.py) against a full scan. Include a long plateau, all keys in one bucket, gaps, keys at the domain limits, decreasing probes and replacement of the list.
