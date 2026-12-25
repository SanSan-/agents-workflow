# Aggregate all submask values with one pass per bit

Use this when many queries combine the values of every subset of a bit mask.

## Decide which operation you need

For `b` independent bits, there are `3^b` ordered pairs `(sub, mask)` with `sub` contained in `mask`. Each bit is absent, present only in the mask, or present in both. If all answers are sums, combine the choices one bit at a time.

```python
def subset_totals(values, bits):
    totals = list(values)
    for i in range(bits):
        step = 1 << i
        for mask in range(1 << bits):
            if mask & step:
                totals[mask] += totals[mask ^ step]
    return totals
```

Supply exactly `2^bits` values. After handling bit `i`, processed bits may be absent or present in each contributing submask. The source of an update has the current bit cleared, so it has not been updated in this pass. This yields `O(b × 2^b)` time and `O(2^b)` words including the returned copy. Use in-place updates only when the input can be consumed.

## Check whether the table fits

At `b = 25`, even one array of eight-byte sums takes 256 MiB. A separate source doubles that payload. For Boolean membership on `S` states, a packed bitset takes `ceil(S/W)` words of width `W`. A full union also visits that many words. Preserve an existing packed layout unless evidence supports a different one.

**Fallback.** A few sparse queries can be cheaper by enumerating their actual submasks. Include the zero submask once and stop there. Verify the largest shift, the empty set, and arithmetic overflow. For `[1, 2, 4, 8]` the totals are `[1, 3, 5, 15]`.
