# Count contributions without enumerating combinations

Use this when the result is a count, sum, or block value and the caller does not need every underlying object. For squared distinct counts, [update the affected starts by their first difference](update-range-moments.md).

## Count each element's appearances

At zero-based index `i` there are `i + 1` legal left endpoints and `n − i` right endpoints. This gives the sum of all contiguous subarray sums in one pass.

```python
def sum_subarrays(values):
    n = len(values)
    return sum(x * (i + 1) * (n - i) for i, x in enumerate(values))
```

For `[2, −1, 3]` the contributions are `6 − 4 + 9 = 11`. With fixed-width arithmetic, `n` independent contributions cost `Θ(n)` time and a constant number of working words. Bound intermediate products before choosing a type. A zero final result can still involve large intermediate values.

## Count pairs by group

For a group of frequency `f`, equal unordered pairs contribute `f(f − 1)/2`. Streaming works too. Add the previous frequency for each arrival, then increment it. Each pair is counted at its second endpoint. Expected time is `O(n)` with a suitable hash table, storage `O(d)` for `d` distinct keys. At 100,000 equal entries the result is 4,999,950,000.

A run of `s` consecutive successes contributes `s(s + 1)/2` nonempty subintervals. An interval crossing a failure requires separate treatment.

## Fold blocks

If the caller needs only a residue, append an entire base-`b` block of length `L` and value `v` with `(acc × b^L + v) mod M`. Preserve leading zeros through `L`. Cache powers or use exponentiation by squaring. Compose mandatory prefixes or suffixes once, preserving order.

**Fallback.** When the contract requires each pair or digit, stream the outputs and charge for their size. Check empty input, repeated keys, negative contributions, and the largest intermediate product.
