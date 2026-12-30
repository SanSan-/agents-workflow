# Find a boundary without scanning every candidate

Use this when a predicate switches once, two sorted inputs share a rank, or a good initial estimate can shorten a search.

## Keep the search invariant visible

For a false-then-true predicate over `[lo,hi)`, return the first true index or the original exclusive upper bound if there is none.

```python
def first_true(lo, hi, valid):
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if valid(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

After each test the unknown region shrinks by at least half up to rounding. A domain of `D` candidates takes `O(log(D + 1))` calls costing `C` each. Add preparation and the peak scratch of one call. Bound arithmetic in the target language, including the subtraction.

If one operation repeats this search on unchanged keys, [compare a moving cursor, proved rank bounds and a high-bit index](../structures/index-sorted-boundaries.md). Count the searches inside every outer probe. The right answer on a plateau depends on which side owns equality.

## Search a real boundary

Use `while (right - left > EPS)` with a named positive tolerance from the contract. The example uses `1e-6` for absolute error. A fixed iteration count hides the dependence on the initial width and requested accuracy. For a relative or mixed error contract, derive the stopping threshold from that contract.

This Java method assumes finite ordered bounds with finite difference, a monotone false-to-true predicate and a feasible right endpoint. The target is the infimum of feasible points in the original interval. For `x > 0` on `[−1, 1]`, the boundary is zero even though zero is infeasible. The method returns a feasible upper bound within the tolerance, including when the whole interval is feasible.

```java
private static final double EPS = 1e-6;

static double firstFeasible(double left, double right, java.util.function.DoublePredicate valid) {
    if (!valid.test(right)) throw new IllegalArgumentException();
    while (right - left > EPS) {
        double mid = left + (right - left) * 0.5;
        if (mid == left || mid == right) throw new ArithmeticException();
        if (valid.test(mid)) right = mid;
        else left = mid;
    }
    return right;
}
```

Each step keeps the boundary inside the bracket. Once its width is at most `EPS`, the upper endpoint is within that distance of the boundary. A rounded midpoint can equal an endpoint at large magnitudes. The example reports an unachievable tolerance explicitly. Use the caller's failure policy or higher precision in that case. An empty feasible region has its own failure path.

For width D, exact halving takes zero steps when D ≤ EPS and otherwise ceil(log₂(D / EPS)) steps. Add one feasibility check at the upper endpoint. With predicate time T and scratch space S, the search takes `O((1 + T)(1 + log(1 + D / EPS)))` time and `O(1 + S)` peak extra space because calls are sequential. Include any input preparation separately. Test a boundary at either end, an interval already within tolerance, an interior transition and adjacent large floating-point values.

## Partition two sorted arrays

For rank `k` counted from one, let `i` values come from the shorter array `A` and `j = k − i` from `B`. Search `max(0, k − len(B)) ≤ i ≤ min(k, len(A))`.

- If `A[i−1] > B[j]`, take fewer values from `A`.
- If `B[j−1] > A[i]`, take more.
- Otherwise the left maximum is the answer. Treat missing endpoints as signed infinities.

Every adjustment eliminates half the remaining cuts. With random access the cost is `O(log(min(n,m) + 2))` time and `O(1)` space. For an even median also use the right minimum and avoid overflow in the average.

For Java, apply the [integer division check](../runtime/optimize-hot-loops.md#check-every-java-division) to the initial rank and every midpoint. With nonnegative bounds and a combined length `n` that fits in an `int`, these expressions preserve the cut and the fractional result.

```java
int rank = n - (n >>> 1);
int mid = lo + ((hi - lo) >>> 1);
double average = ((long) leftMax + rightMin) / 2.0;
```

The rank is the ceiling of half the length. The midpoint rounds down. The last expression is only for an even, nonempty input with two `int` neighbors. For `n = 2_147_483_647` the rank is `1_073_741_824`. The mean of the minimum and maximum `int` values is `-0.5`. Check [rounding and overflow](../../tests/test_search_strategies.py) independently.

**Fallback.** A linked list can spend linear time just reaching a midpoint. Use a merge cursor if access is sequential. Validate equal values across the cut, one empty input, forbidden ranks, and the first and last possible cuts.
