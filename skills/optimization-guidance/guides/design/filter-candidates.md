# Eliminate groups of candidates before exact checks

Use this when a cheap bound, necessary condition, or shared constraint can rule out many expensive transitions at once.

## Price the filter

For a filter costing `F`, a pass fraction `p`, and a downstream check costing `C`, compare `F + pC` with `C`. If survivors are harder, estimate their conditional cost. Benchmark a case where every candidate survives.

A necessary fragment missing from a sequence rules it out. All fragments appearing in isolation cannot establish that one valid path contains them together. Use the exact check on survivors. When local choices come from a small fixed set, precompute a direction mask per symbol. Intersect it with currently allowed directions during the search. A static mask cannot capture path-specific obstacles. If preprocessing costs more than a short search, delay it until branching grows.

When the same dead end is reached through many prefixes, [propagate feasibility backward from the last required step](../algorithms/filter-path-suffixes.md). Drop a restriction only if every exact completion survives the relaxation. Count the patterns that need the filter, the layers built before rejection and the exact calls left after filtering.

## Turn a sum into a bound

For a path with steps `i = 0…m−1`, expand the weighted differences.

```text
sum a[i] * (x[i + 1] - x[i])
= a[m - 1] * x[m] - a[0] * x[0]
  + sum over i = 1…m−1 of (a[i - 1] - a[i]) * x[i]
```

At fixed coefficients, minimize each interior term by choosing its lower endpoint when the coefficient is nonnegative and its upper endpoint otherwise. Independent intervals make this exact. Dropping coupling constraints gives a lower bound for minimization.

If predecessor coefficients are ordered, the sign splits the choices into a prefix and a suffix. When each side separates into a predecessor term and a destination term, maintain a running minimum in each direction. Two linear sweeps replace `m²` comparisons, with `O(m)` storage for the saved minima. Include sorting unless order was already available.

## Keep the guarantee explicit

**DO** skip a group only when its most favorable completion cannot improve the incumbent. Preserve equality when ties matter. Handle immediate terminal transitions separately.

**DON'T** claim exact optimality because a candidate failed to enter a bounded beam. This proves only that the chosen beam would be unchanged. Use a complete method if the contract requires an optimum.

**Verify** the bound against exhaustive costs for small cases, including equality, empty groups, and constraints that couple two adjacent states.

## Filter and score candidates as they are generated

Suppose a candidate consists of two straight lines on a fixed interval. Their vertical separation must be strictly positive and strictly decreasing. The gap is affine, so check `gapLeft > gapRight > 0` at the endpoints before any detailed fit. A curved boundary could dip below zero between endpoints. Even for straight lines, passing this check says nothing about whether all interior observations fit.

For a single winner, compute the two gaps from primitive coordinates, evaluate the exact score only for survivors, and retain just the winning identity, score and tie information. Delay construction of a detailed result until the winner is known. If a scratch record is reused, copy the winning fields before the next iteration. With exact ties preserve the required order. For several winners compare [bounded selection](../structures/select-top-k.md). If candidates influence one another, prove a discarded candidate has no remaining role.

For `m` candidates, `s` survivors and exact test cost `C`, this takes `O(m + sC)` work plus generation and final output. Holding a single fixed-size winner costs constant extra space beyond the generator and score scratch. A loop that still constructs one object per candidate can allocate `Θ(m)` objects in total. On Java, check [allocation pressure](../runtime/reduce-java-allocations.md) separately. When `s = m` and each test rereads a full window, look for shared range summaries or a bound on the best possible score before accepting the product. A nondecomposable score may require all samples per candidate.

**Verify** [the streamed winner](../../tests/test_algorithms.py) against full evaluation. Include ties, touching lines, a failed interior check and distributions where every candidate survives or all fail.
