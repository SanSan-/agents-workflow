# Select affordable items in a static range

Use a weighted wavelet matrix for repeated budget queries on immutable nonnegative prices with equal benefit per item.

## Prove that a value prefix is optimal

If an expensive chosen item can be replaced by a cheaper unchosen one without losing benefit, an optimum takes the cheapest items first. With prices `[7,2,5,2]` and budget 9, take both twos and the five. Different benefits or interactions between items invalidate this proof.

## Descend once

Require a nonnegative budget. For `d` distinct prices, assign ranks `0…d−1` in increasing order. For each bit from high to low, stably partition the current sequence into zero and one groups. Save two prefixes at that level. Let `z(i)` count zero-bit entries before position `i`, `s(i)` sum their original prices, and `Z = z(n)`.

```text
taken = 0
for each level:
    if l == r: return taken
    cost = s(r) - s(l)
    if cost <= budget:
        budget -= cost
        taken += z(r) - z(l)
        l, r = Z + l - z(l), Z + r - z(r)
    else:
        l, r = z(l), z(r)
```

Both endpoint assignments use the old endpoints. Stability maps each group from `[l,r)` into a contiguous slice of the next level. If the remaining interval is empty, return `taken`. Otherwise it contains a single price `v`. Add its entire length if `v = 0`, or `min(r − l, floor(budget/v))`.

## Check whether the index pays off

For `d ≥ 1` distinct prices, `h = ceil(log₂ d)`. Each level partitions `n` entries and saves two prefixes. Including the reordered array, time and memory after compression are `O(n(h + 1))` with full-width prefixes. Ranking by sorting adds `O(n log n)` time. Each query takes `O(h + 1)` time and constant working storage.

**Fallback.** Use a direct selection or sort for a few short slices. Reestimate build cost after updates. Verify empty intervals, one distinct value, zero prices, insufficient budget, exact equality, and non-power-of-two rank counts against sorted slices.
