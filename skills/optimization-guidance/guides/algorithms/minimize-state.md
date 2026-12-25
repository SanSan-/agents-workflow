# Keep only information that changes future decisions

Use this when a search stores full histories or keeps revisiting old combinations in a small state space. For approximate keys, [challenge a collision with the same next action](verify-state-merges.md).

## Test state equivalence

Pick two histories mapped to the same state. For every valid continuation, they must have identical feasible actions and equivalent contributions to the objective. Preserve multiplicity when counting. For divisibility of binary prefixes by five, the remainder is enough. Appending bit `b` replaces `r` with `(2r + b) mod 5`. Five states replace an unbounded integer.

When a global operation changes a balance by one of a few deltas, enumerate those deltas and look for matching prefix states. Check feasibility of the operation as well as the balance.

## Grow a closure one layer at a time

For a commutative operation on two different known elements, append unseen results to one bounded array. Save the layer boundary before generating the next layer.

```text
previous = 0
while previous < size:
    end = size
    for j in [previous, end):
        for i in [0, j):
            value = combine(items[i], items[j])
            if value is new:
                mark value and append it at size
                increment size
    previous = end
```

Each pair is processed when its later element enters a layer. With `S` reachable states and constant-time membership, that is `O(S²)` time and `O(S)` storage for discovered states. A dense membership table also costs its full domain. Include self-pairs when allowed and both orders for directed operations.

**DO** check initial seeds and stop on insertion when the first completed layer determines the answer. If the objective counts the sum of both derivation costs, discovery depth alone is insufficient.

## When to precompute

For 343 possible states, a full 32-bit transition table costs `343² × 4 = 470,596` payload bytes. Building it also evaluates every pair. Prefer cached coordinates or direct computation when only a few states appear. Test seed duplicates, cycles, and a target requiring two newly generated operands.
