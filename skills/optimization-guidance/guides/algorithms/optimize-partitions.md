# Narrow the split points in partition and interval DP

Use this when dynamic programming (DP) tests every split point. First distinguish a new row built from a completed row from a range split into two shorter ranges.

## One layer of contiguous partitions

Let `P[j]` be the sum of the first `j` nonnegative values. Split the prefix into exactly `g` nonempty segments and minimize the sum of squared segment sums. For the last segment `[k,j)`, the candidate is `prev[k] + (P[j] − P[k])²`, with `g − 1 ≤ k < j`. Initialize one group directly with `P[j]²` for `j ≥ 1`.

Why can a later endpoint keep or advance its leftmost minimizing split? For `a < b < j`, subtract the cost at `b` from the cost at `a`. The difference is a constant plus `2P[j](P[b] − P[a])`. It cannot decrease as `j` grows. Once `b` strictly beats `a`, it stays ahead. Newly eligible splits are farther right.

Compute the middle endpoint first. If its split is `k`, restrict the left endpoints to splits at most `k` and the right endpoints to splits at least `k`. The bounds on both sides include `k`.

```python
def partition_row(prefix, prev, groups):
    n = len(prefix) - 1
    row = [None] * (n + 1)

    def fill(lo, hi, first, last):
        if lo > hi:
            return
        mid = (lo + hi) // 2
        value, split = min(
            (prev[k] + (prefix[mid] - prefix[k]) ** 2, k)
            for k in range(first, min(last, mid - 1) + 1)
        )
        row[mid] = value
        fill(lo, mid - 1, first, split)
        fill(mid + 1, hi, split, last)

    fill(groups, n, groups - 1, n - 1)
    return row
```

Call for `2 ≤ groups ≤ n` with a completed previous row. Tuples choose the earliest split on ties. For `[1,2,3]` the two splits at the last endpoint give `1 + 25` and `9 + 9`, so the minimum is 18.

Each recursion depth scans at most the original split span plus one shared boundary per split. That is `O(n)` work at each of `O(log(n + 1))` depths with constant-time cost arithmetic. For `g` groups the bound is `O(gn log(n + 1))` time, `O(n)` working slots for prefixes and two rows, and `O(log(n + 1))` stack frames. Storing all choices for reconstruction costs `O(gn)`. For this quadratic cost, [ordered linear functions](query-line-minima.md) can reduce each row further.

**Counterexample.** For `[1,2,3,−5]` and two groups, the optimal split moves from 2 at length 3 back to 1 at length 4. Retain the full split range or use a method valid for arbitrary prefix order.

## A split into two subintervals

For inclusive endpoints, Knuth optimization applies to a different recurrence.

```text
D[i,i] = 0
D[i,j] = W(i,j) + min over i <= k < j of D[i,k] + D[k+1,j]
```

Let `K[i,j]` be the **rightmost** minimizing split and `K[i,i] = i`. Prove `K[i,j−1] ≤ K[i,j] ≤ K[i+1,j]`. Sufficient conditions on `W` for every `a ≤ b ≤ c ≤ d` are containment monotonicity `W(b,c) ≤ W(a,d)` and the quadrangle inequality `W(a,c) + W(b,d) ≤ W(a,d) + W(b,c)`. A sum of nonnegative weights satisfies both, the second with equality.

Fill by increasing interval length. Search from `K[i,j−1]` through `min(j−1,K[i+1,j])`. For a fixed length, successive upper and lower bounds come from consecutive entries on the preceding diagonal. Their differences telescope to at most `n` plus one candidate per interval. With constant-time `W`, this takes `O(n²)` time and `O(n²)` entries across the two tables, down from cubic time.

**Verify** small full tables including the tie rule, equal weights, zero weights, one element, maximum group count and a cost that breaks the assumptions. Random agreement cannot prove monotonicity.

See [divide and conquer DP](https://cp-algorithms.com/dynamic_programming/divide-and-conquer-dp.html) and [Knuth's optimization](https://cp-algorithms.com/dynamic_programming/knuth-optimization.html) for the distinct proof obligations.
