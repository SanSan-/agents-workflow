# Check whether merging nearby states loses a solution

Use this for rounded coordinates, approximate state keys, beam search and compressed dynamic programs. Decide separately whether the returned witness is feasible and whether it meets the objective.

## Challenge a collision with a continuation

Choose two reachable states that the proposed key maps together. Fix the same continuation and test it at the tightest boundary. Suppose two paths have the same time, horizontal position `593`, velocity and direction. Heights `52` and `54` share the bucket `floor(height / 8)`. The next full step is `(386, −104)`. At horizontal position `750` the height must be at most `10`. With linear interpolation, the exact test is

```text
(height - 10) * 386 <= 104 * (750 - 593)
```

The right side is `16,328`. The left sides are `16,212` and `16,984`. Keeping the higher state alone loses the valid continuation. A lower bound on height can reverse the preference. Prove the denominator is positive, bound products, and apply rounding only where the contract requires it.

A coarse bucket can accelerate lookup. Compare the full state within the bucket, or discard a state only when a retained one can match **every** permitted continuation at no greater total cost for minimization. Preserve counts and tie order when requested. Check [state equivalence](minimize-state.md) and [pruning](prune-search.md) independently.

## Certify the result

Replay the chosen actions against the original rules. For minimization with positive optimum, let `U` be the resulting feasible cost and `L` a positive proved lower bound on the optimum. A relative allowance `p/q ≥ 1` is certified if `qU ≤ pL`. Failure of this sufficient test leaves the guarantee unresolved. Tighten the bound or recover all unproved discarded branches. A feasible replay alone cannot certify the ratio.

For example, a feasible cost `116` with exact optimum `100` misses a `115%` contract. With only a lower bound of `99` and cost `115` the test is inconclusive. Another path of cost `100` alone establishes an upper bound on the optimum and can disprove a claim for `116`. It cannot certify a claim for `115`. Handle a zero optimum using the original inequality or an exact solution.

For the two heights above, suppose the valid fast path costs `1315/386` and a search that lost it returns another feasible path costing `1157/274`. The ratio to the fast path is about `1.23949`. The optimum can only be cheaper than or equal to the fast path. This one witness suffices to reject the returned cost under a `115%` limit, even without proving the witness optimal.

## Price the fallback

With `sᵢ` retained states in layer `i`, `aᵢ` actions per state and constant-cost legality checks, generation takes `O(Σ sᵢ aᵢ)`. Expected constant lookup needs exact equality and suitable hashing. Scanning a bucket of up to `bᵢ` entries per candidate adds a factor of `1 + bᵢ`. Rolling layers retain `O(max sᵢ)` states. Stored backpointers can retain `O(Σ sᵢ)`. Replay costs one legality check per action. Include all retries and the complete search when needed. A fixed beam caps one attempt and can discard the only optimum.

**Verify** [a collision and a ratio boundary](../../tests/test_algorithms.py), reverse insertion order, and compare small instances with exhaustive search. If a deadline prevents certification, report the missing guarantee.
