# Replace a count dimension with a penalty search

Use this when dynamic programming repeats a pass for each allowed count and an exact penalized optimizer is available.

## Find the count boundary

For an exact count `k`, let `F(k)` be the optimal reward. One pass should return `G(p) = max_k(F(k) − p × k)` and the winning count. Break ties consistently, for example toward more objects. Adding the two optimality inequalities for `p₁ < p₂` gives `(p₂ − p₁)(k₁ − k₂) ≥ 0`. Higher penalties never increase the winning count.

For **at most** `m` objects, test zero penalty first. If the unconstrained winner is feasible, it is optimal. Otherwise use nonnegative penalties. For any feasible `k ≤ m`, we have `F(k) ≤ G(p) + p × k ≤ G(p) + p × m`. This upper bound is attained if `m` wins at that price.

For **exactly** `m`, either sign of penalty is possible. Return `G(p) + p × m` only if `m` maximizes the penalized reward. A matching count suffices. If the two extreme winners **at the same price** bracket `m`, prove that every intervening count is attainable and that successive reward increments never increase. Subtracting a linear penalty preserves this discrete concavity, so all intervening counts also win.

For rewards `[0,5,8,11]` and penalty 3, the penalized values are `[0,2,2,2]`. Counts 1 and 3 tie and the increments `5,3,3` never increase, so the exact reward at count 2 is `2 + 3 × 2 = 8`. Winners at two different prices alone do not justify this step.

**DON'T** infer exact recovery from monotonicity alone. With rewards `[0,1,4]`, penalty 2 ties counts 0 and 2. The formula gives 2 for count 1, whose true value is 1. Retain a count-aware solver when the proof fails.

## Use interpolation as a probe

Recover each winning raw reward `S = G(p) + p × k`. The two winning lines intersect at the following price.

```text
probe = (S1 - S2) / (k1 - k2)
```

Round to an interior candidate on the allowed grid. A third winner may lie above both lines. Always run the exact pass for the current interval. An aggregate over a larger range can seed the search, never certify a subrange.

If counts coincide, the probe is outside the bracket, or the previous probe removed less than half the interval, bisect. Ensure each iteration removes a candidate. Protect products and differences from overflow.

**Cost.** Every two probes at least halve the remaining candidates up to rounding. For `D` integer prices and pass cost `C`, allow `O(C log(D + 1))` time plus setup. Reuse one pass buffer and keep the bracket in constant space.

**Verify** flat regions, skipped counts, equality at the limit, extreme prices, and tiny cases against exact count tables.

## Look for ordered differences within a pass

A single price probe can still repeat a binary search on every part of a range. First derive the exact comparison that changes the winning count. For example, suppose `A[k]` is the minimum cost of serving exactly `k` units for every `k = 0…t`, with `t ≥ 1`. In this minimization example `p` rewards each additional unit. Define

```text
score(k) = 2 A[k] - p k
D[i] = A[i + 2] - A[i]                     for 0 ≤ i < t - 1
score(i + 2) - score(i) = 2 (D[i] - p)
```

Within one parity a step of two is worthwhile through equality if ties favor larger counts. To use a **single** boundary, prove `D[i] ≤ D[i+1]` across both parities, for example by proving `A[i+1] + A[i+2] ≤ A[i] + A[i+3]` from the feasible choices. If this holds, let `r` be the first index with `D[r] > p`, using `t - 1` if none exists. All steps starting before `r` are nonincreasing in score and all steps starting there or later increase it. The rightmost minimizers of the two parities are `r` and `r+1`. Evaluate both using the full costs, including any endpoint constraints.

For `A = [0, 3, 3, 8, 8]` the adjacent increments alternate, but `D = [3, 5, 5]`. At `p = 5` the search returns `r = 3`. Counts 3 and 4 score 1 and −4. Count 2 also scores −4, so picking the rightmost minimum gives 4. This determines the probe result. Exact recovery of a requested count still needs its own proof.

**Counterexample.** For `A = [0, 3, 5, 6, 12, 12]` the two lists `[5, 7]` and `[3, 6]` are ordered separately, but `D = [5, 3, 7, 6]` is unsorted. At `p = 4` counting the one qualifying difference would suggest counts 1 and 2. Both score 2, while counts 0 and 3 score 0. Search each parity separately when only that order holds. If neither order holds, use the exact optimizer.

With constant-time access, compute each difference from two entries in a wide type. One list needs `O(log(t + 1))` time and constant scratch per price. For repeated probes, [narrow the rank interval](../structures/index-sorted-boundaries.md) within each list. Sum over lists and probes, including index construction, merging boundary states and output. Test [ties and noninterleaving sequences](../../tests/test_search_strategies.py) against exhaustive scoring.

## Recover a count from adjacent prices only after proving the slope

Let `H(p) = min_k(2 A[k] − p k)` for the minimization above. A tie at `p` favors the largest winning count immediately to its right, since that line decreases fastest. If this line stays optimal until `p+1`, its slope gives `k = H(p) − H(p+1)`. The raw cost is `(H(p) + p k) / 2`. Keep the sign consistent with the chosen objective.

For integer `p`, integral costs and globally ordered two-step differences, the rank cannot change inside `(p, p+1)`. The remaining two counts are adjacent. Their lines can cross only at `2(A[r+1] − A[r])`, an integer. This proves the slope condition for this model. At `p = 5` in the ordered example, `H(5) = −4` and `H(6) = −8` give count 4 and cost 8.

For a fractional starting price, the interval can contain a crossing even with ordered differences. With `A = [0, 1, 3]`, the winner changes from 0 to 1 at price 2. The difference `H(1.5) − H(2.5) = 0.5` cannot be a count.

Integral costs alone are insufficient. For `A = [0, 1, 1, 1]` the winner switches from 0 to 3 at `p = 2/3`. The adjacent values `H(0) = 0` and `H(1) = −1` would suggest count 1, which wins at neither price. Carry the winning count explicitly when the slope condition is unproved. Two values cost constant extra space. Include the second pass in the time bound unless both values are already maintained.

## Compare the actual pass counts

Before removing a count dimension, bound the feasible count. For disjoint intervals of minimum positive length `L` and an upper limit `m`, at most `q = min(m, floor(n/L))` fit. If the limit cannot bind, try one unconstrained pass. Otherwise [count layers](reduce-dp-work.md) require at most `q` scans. Compare `q × layerCost` with the zero-price pass plus all search and recovery passes times their respective costs. Include setup, tie handling, reconstruction and initialization of the live buffers.

For example, suppose a full price search uses one zero-price pass and 30 more passes. With equal per-pass costs two layers visit far fewer positions, while 200 layers visit more. This example assumes the zero-price optimum exceeds the limit. If it already qualifies, the search stops after one pass. A price pass can also carry more fields per state. Use the actual range of prices and input sizes. Verify [the crossover and a skipped count](../../tests/test_algorithms.py) before choosing a threshold. Keep the exact layer solver when recovery is unproved.
