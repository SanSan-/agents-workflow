# Count a small family before building a digit DP

Use this for numeric range predicates, periodic suffixes, divisor searches, and expensive recalculation after a deletion.

## Separate the predicates

For a closed range, count up to `R` and subtract the count up to `L − 1`. Handle the smallest supported value explicitly. For a union, add the individual counts and subtract the intersection. If one family is small, enumerate it once and test the other predicate only on those candidates.

For example, strictly increasing decimal digits determine a number from a subset of digits. Generate valid forms without leading zeros, decide whether zero counts, sort, and use an upper bound. Reserve digit DP for the remaining property. If two predicates share a legal prefix, compute its rank once and keep separate remainder states. Prove a suffix period before counting full periods with division.

## Pair divisors

```python
from math import isqrt

def divisor_count(n):
    count = 0
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            count += 1 if d * d == n else 2
    return count
```

For positive `n`, one member of each pair is at most `√n`. This takes `O(√n)` fixed-width divisions and constant working space. Use `d ≤ n / d` with integer division if the product might overflow.

## Bound exceptional deletions

For at least two positive values, let `g` be their greatest common divisor and `gᵢ` the result without item `i`. First prove that deleting an item with `gᵢ = g` cannot improve the objective. Only then restrict expensive recalculation to `gᵢ > g`.

After dividing all values by `g`, choose a prime dividing each exceptional `gᵢ/g`. It divides every normalized item except `i`, so exceptional indices have distinct witnesses. For `k` exceptions, any exceptional item is divisible by the other `k − 1` primes. Thus `2^(k−1) ≤ max(a)/g`.

Find all `gᵢ` via prefix and suffix divisors in two passes using `O(n)` storage. A linear pass for each exception plus the baseline takes `O(n(1 + log(max(a)/g)))` word-level operations when counting each GCD as one. Charge up to another `O(log(max(a) + 1))` factor for Euclid's remainder steps.

**Verify** perfect squares, a boundary splitting a period, all equal inputs, and deletions that change a secondary objective while preserving the GCD.
