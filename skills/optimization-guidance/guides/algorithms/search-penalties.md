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

## Compare the actual pass counts

Before removing a count dimension, bound the feasible count. For disjoint intervals of minimum positive length `L` and an upper limit `m`, at most `q = min(m, floor(n/L))` fit. If the limit cannot bind, try one unconstrained pass. Otherwise [count layers](reduce-dp-work.md) require at most `q` scans. Compare `q × layerCost` with the zero-price pass plus all search and recovery passes times their respective costs. Include setup, tie handling, reconstruction and initialization of the live buffers.

For example, suppose a full price search uses one zero-price pass and 30 more passes. With equal per-pass costs two layers visit far fewer positions, while 200 layers visit more. This example assumes the zero-price optimum exceeds the limit. If it already qualifies, the search stops after one pass. A price pass can also carry more fields per state. Use the actual range of prices and input sizes. Verify [the crossover and a skipped count](../../tests/test_algorithms.py) before choosing a threshold. Keep the exact layer solver when recovery is unproved.
