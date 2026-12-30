# Eliminate groups of candidates before exact checks

Use a cheap bound, necessary condition or shared constraint to reject candidates only when rejection cannot remove a valid answer. Passing the filter still requires the exact check unless the condition is also sufficient.

## Price the filter

For a batch of `n > 0` candidates, let `B` be extra setup for the batch, `F` the screening cost per candidate and `s` the number that pass. Let `D` be the mean direct cost over the batch and `C` the mean remaining cost **among survivors**. Survivors can be harder to check, or they may reuse work done by the filter. Compare the same inputs and outputs.

Place the guide ID beside **each** cost formula. In a list, repeat it in both bullets. A single introduction can disappear when a reader quotes one route. Give each formula once and reuse it for the numerical cases.

| Route and guide | Total work | Work per input for `p = s/n` |
| --- | --- | --- |
| Direct · `filter-candidates` | `nD` | `D` |
| Filter then verify · `filter-candidates` | `B + nF + sC` | `B/n + F + pC` |

With no survivors, exact verification (`filter-candidates`) costs zero. For fixed prices and `C > 0`, screening (`filter-candidates`) saves work when `p < (D − F − B/n) / C`. Equality is a tie. Check whether the crossover is reachable. When prices vary with the input mix, evaluate each mix separately.

## Check when every candidate passes

**Include this boundary in the answer**, even if the user only supplied typical rates or asked for a short recommendation. Substitute `s = n` and compare both routes on that input. For the supplied survivor count and for the boundary, show how many exact checks remain, both totals, the difference and which route to choose. State a tie explicitly. If the counts coincide, one comparison suffices. If the contract rules out full passage, justify the greatest feasible survivor count and evaluate it instead.

- With identical exact work, screening (`filter-candidates`) adds `B + nF` while keeping all `n` checks. Prefer direct evaluation for this input if the extra cost is positive.
- With different prices or reusable work, compare screening (`filter-candidates`) at `B + n(F + C₁)` with direct evaluation (`filter-candidates`) at `nD₁`. Here `C₁` and `D₁` refer to the all-pass input. Use fixed tariffs when given. If only typical averages are known, keep the costs symbolic and say what to measure. No rejection maximizes the count of checks, but need not maximize elapsed time.

For example, consider ten candidates with the same exact test on either route.

- Direct (`filter-candidates`) costs `10 × 10 = 100` units for ten exact tests.
- Screening (`filter-candidates`) costs `20 + 10 × 2 + 10s` units for setup, ten preliminary checks and `s` exact tests.

### Show both bills together

Compute the saving (`filter-candidates`) as `Δ(s) = nD − (B + nF + sC)`. Positive values favor screening. Negative values favor direct verification. Keep unknown prices symbolic.

Use one column per survivor count and one labeled row per calculation. **If the user wants exactly two invoice lines for the observed batch**, give those lines first with their own IDs. Put the comparison below in the allowed explanation. The ID in a sentence saying that everyone passes does not cover later sentences with the two bills and their difference. If the entire response is limited to two lines, keep each route on its own labeled line and include the decision with the difference on the second line.

| Calculation and guide | Five survivors | Six survivors | All ten pass |
|---|---|---|---|
| Direct · `filter-candidates` | 100 | 100 | 100 for ten exact checks |
| Screen then verify · `filter-candidates` | 90 | 100 | 140 including all ten exact checks |
| Difference · `filter-candidates` | `100 − 90 = 10`, screening saves 10 | `100 − 100 = 0`, a tie | `100 − 140 = −40`, direct saves 40 units |

If the pass rate is only known afterwards, use the comparison to choose a policy for future batches. A known workload mix and a requirement to minimize the worst bill can lead to different choices.

[Check the counts and costs](../../tests/test_algorithms.py) on empty, mixed and full survivor sets. When measuring performance, benchmark the all-pass input against direct evaluation on the same data. Keep calculated costs separate from observed timings.

## Separate the bill from the computation

A fixed fee tells you what the provider charges. It gives no bound on the provider's time or storage. If the user requests a short price comparison within a larger answer, keep that block as requested. Then show preparation, processing, delivery and total separately, with time and peak space for each. Respect a format limit on the entire answer.

For example, a local program receives a stream of fixed-size records and returns the positions of exact matches. Let `r` be the number of matches. Both routes use a fixed-size reference and constant-time tests. The program can emit each match immediately.

| Operation and guide | Decision and condition | Time and why | Peak memory and why |
|---|---|---|---|
| Prepare · `filter-candidates` | Read the reference once | `O(1)` for a fixed width | `O(1)` for the reference |
| Process · `filter-candidates` | Test each record directly or screen and verify immediately | `O(n)` for n direct checks or n screens and at most n exact checks | `O(1)` for the reference and one record |
| Deliver · `stream-io` | Emit each matching position in order | `O(r)` for r writes | `O(1)` for a bounded buffer |
| Total · `filter-candidates` | Scan once with a streaming consumer | `O(n)` since r is at most n | `O(1)` since no survivors or results accumulate |

If the caller requires an array, delivery (`stream-io`) retains `O(r)` output words for r positions. The total (`filter-candidates`) then needs `O(1 + r)` live words for the scan and its result. Also count any input array that stays resident. With ten survivors but only two exact matches, check that only those two positions are returned.

## Preserve the exact check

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
