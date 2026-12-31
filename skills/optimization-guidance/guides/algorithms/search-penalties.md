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

**Search cost** (`search-penalties`) is `O(C log(D + 1))` time plus setup for `D` integer prices and pass cost `C`, since every two probes at least halve the remaining gap up to rounding. Search storage (`search-penalties`) consists of one reusable pass buffer and a constant-size bracket.

**Verify** flat regions, skipped counts, equality at the limit, extreme prices, and tiny cases against exact count tables.

### Count new passes for each stopping rule

Take `F = [0, 9, 14, 17]`, a limit of two objects and ties toward larger counts. The same request already has `(G, k) = (11, 3)` at price 2 and `(3, 1)` at price 6. The winning lines meet at `(17 − 9) / (3 − 1) = 4`. The exact pass at 4 returns `(6, 2)`, so `6 + 4 × 2 = 14` is attainable and meets the upper bound.

Early recovery (`search-penalties`) needs one new pass at 4 to return the value. Adjacent-price verification (`search-penalties`) needs two new passes from the same starting point, at 4 and then at 3, if the caller also requires the last price above the count limit and the first price within it. At 3 the scores for counts 2 and 3 tie at 8, so count 3 wins.

End-to-end work (`search-penalties`) for early recovery is three passes including the two saved results. End-to-end work (`search-penalties`) for the adjacent pair is four passes including those same results. Both routes reuse one pass buffer (`search-penalties`) because calls run sequentially. Count any zero-price probe separately if it was also executed. These counts depend on the supplied bracket and the requested output. A skipped count still needs a recovery proof or the exact solver.

Generalize the count before multiplying by the cost of a pass. Let `W = R − L` be the **gap** between two evaluated integer prices on opposite sides of the count boundary. For a wider interval, evaluate one strictly interior proposal. If the caller still needs a boundary, let `h` be the remaining gap and use midpoint bisection thereafter.

| Case and guide | New passes | Reason |
|---|---|---|
| Requested value already certified · `search-penalties` | `0` | A saved feasible solution meets the upper bound |
| First proposal certifies the requested value · `search-penalties` | `1` | Only that interior price is new |
| Boundary required and `W = 1` · `search-penalties` | `0` | Both adjacent prices are already known |
| Boundary required and `W > 1` · `search-penalties` | At most `1 + ceil(log2 h)` | The proposal leaves `1 ≤ h ≤ W − 1` and every midpoint leaves at most half the gap rounded up |

The bound for a wide interval (`search-penalties`) is at most `1 + ceil(log2(W − 1))` new passes before the proposal is known. If a result certifies the value alone, continue when the caller also asks for the boundary. Repeated interpolation needs its own progress guarantee. Charge saved endpoints only once in the end-to-end count if they were computed during this request.

### Account for the returned value

For a value-only query, suppose an exact pass costs `C` time and `S` live words including the input, `D ≥ 2` prices are available, and all recovery operations fit in a machine word. Assume a matching count or a proved recovery condition. The same guide supports several distinct decisions.

| Operation and guide | Decision and condition | Time and why | Peak memory and why |
| --- | --- | --- | --- |
| Prepare · `search-penalties` | Check the price bracket | `O(C)` for two endpoint passes | `O(S + 1)` for one pass and two winners |
| Process · `search-boundaries` and `search-penalties` | Halve after a weak probe | `O(C log(D + 1))` for the bounded search | `O(S + 1)` with reused scratch |
| Deliver · `search-penalties` | Recover the certified scalar | `O(1)` for one multiply and add | `O(S + 1)` if the pass buffer remains live |
| Total · `search-penalties` | Return one optimum | `O(C log(D + 1))` including the endpoints | `O(S + 1)` with sequential passes |
| Fallback total · `search-penalties` and `compare-costs` | If recovery is unproved, run an exact solver costing `E` time and `M` live words | `O(C log(D + 1) + E)` for the search followed by that solver | `O(max(S, M) + 1)` if scratch is released between them |

### Count all calls and check buffer lifetimes

Keep the total call count and each live set in [labeled rows](../../SKILL.md#write-one-row-per-case). Suppose both endpoints were computed for this request. Let `q` count subsequent price calls. Let `E` and `M` denote the exact solver's time and peak words. Each stage includes the shared input once. Let `B` be the part of the price scratch that can survive into the exact solver, separate from its `M` words. Ignore constant control state.

| Pass accounting and guide | Time or live words | Why |
| --- | --- | --- |
| All price calls · `search-penalties` | `2 + q` | Count each endpoint once, even if the first interior proposal succeeds |
| Price stage · `search-penalties` | `(2 + q)C` time and `S` words | Sequential calls reuse the same scratch |
| Exact stage after release · `search-penalties` | `E` time and `M` words | The price scratch is gone |
| Exact stage with retained scratch · `search-penalties` and `compare-costs` | `E` time and `M + B` words | The retained buffer coexists with the exact solver |
| Combined after release · `search-penalties` | `(2 + q)C + E` time and `max(S, M)` words | Add sequential work and take the larger live set |
| Combined with retained scratch · `search-penalties` and `compare-costs` | `(2 + q)C + E` time and `max(S, M + B)` words | Only the retained part overlaps |

If the caller supplies the endpoints, charge only the new calls to the request. Include a zero-price check only if it was actually run and has not already been counted. For a witness, add a row for any reconstruction pass and the storage it retains. Keep the explanation of why recovery works separate from these costs.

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

With constant-time access, compute each difference from two entries in a wide type. One list (`search-penalties`) needs `O(log(t + 1))` time and constant scratch per price. For repeated probes, [narrow the rank interval](../structures/index-sorted-boundaries.md) within each list. Sum over lists and probes, including index construction, merging boundary states and output. Test [ties and noninterleaving sequences](../../tests/test_search_strategies.py) against exhaustive scoring.

## Recover a count from adjacent prices only after proving the slope

Let `H(p) = min_k(2 A[k] − p k)` for the minimization above. A tie at `p` favors the largest winning count immediately to its right, since that line decreases fastest. If this line stays optimal until `p+1`, its slope gives `k = H(p) − H(p+1)`. The raw cost is `(H(p) + p k) / 2`. Keep the sign consistent with the chosen objective.

For integer `p`, integral costs and globally ordered two-step differences, the rank cannot change inside `(p, p+1)`. The remaining two counts are adjacent. Their lines can cross only at `2(A[r+1] − A[r])`, an integer. This proves the slope condition for this model. At `p = 5` in the ordered example, `H(5) = −4` and `H(6) = −8` give count 4 and cost 8.

For a fractional starting price, the interval can contain a crossing even with ordered differences. With `A = [0, 1, 3]`, the winner changes from 0 to 1 at price 2. The difference `H(1.5) − H(2.5) = 0.5` cannot be a count.

Integral costs alone are insufficient. For `A = [0, 1, 1, 1]` the winner switches from 0 to 3 at `p = 2/3`. The adjacent values `H(0) = 0` and `H(1) = −1` would suggest count 1, which wins at neither price. Carry the winning count explicitly when the slope condition is unproved. Holding both values (`search-penalties`) costs constant extra space. Include the second pass in the time bound unless both values are already maintained.

## Compare the actual pass counts

Before removing a count dimension, bound the feasible count. For disjoint intervals of minimum positive length `L` and an upper limit `m`, at most `q = min(m, floor(n/L))` fit. If the limit cannot bind, try one unconstrained pass. Otherwise [count layers](reduce-dp-work.md) require at most `q` scans. Compare `q × layerCost` with the zero-price pass plus all search and recovery passes times their respective costs. Include setup, tie handling, reconstruction and initialization of the live buffers.

Suppose the zero-price winner exceeds the limit. A full search (`search-penalties`) might take one zero-price pass and 30 more passes. With equal per-pass costs, two count layers (`reduce-dp-work`) then cost less and 200 layers (`reduce-dp-work`) cost more. A feasible zero-price winner (`search-penalties`) ends the search after one pass. A price pass can also carry more fields per state. Use the actual range of prices and input sizes. Verify [the crossover and a skipped count](../../tests/test_algorithms.py) before choosing a threshold. Keep the exact layer solver when recovery is unproved.
