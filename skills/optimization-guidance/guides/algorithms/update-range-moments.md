# Update a sum of squares using first differences

Use this when many scores change by the same increment and the caller needs one aggregate. Derive the change to the answer before storing a nonlinear value at every tree node.

## Identify the affected starts

Sum the squared number of distinct values over all nonempty subarrays. Fix the right endpoint `r` and let `c[i]` be the distinct count for start `i` before appending `x`. Initialize the new start `c[r]` to zero. If `x` last appeared at `p`, only starts in `[p + 1, r]` gain one. Earlier starts already include that occurrence. Use `p = −1` when absent.

For each affected start, `(c + 1)² − c² = 2c + 1`. Keep a scalar `current` for the sum of squares at this endpoint. The index needs only the old sum of counts and a range addition.

```text
current = total = 0
for r, x in input order:
    left = onePastLast.get(x, 0)
    old = index.sum(left, r)
    current += 2 * old + (r - left + 1)
    index.add(left, r, 1)
    onePastLast[x] = r + 1
    total += current
```

| Input prefix | Affected starts | Old sum | New counts | Current | Total |
| --- | --- | ---: | --- | ---: | ---: |
| `[1]` | `[0,0]` | 0 | `[1]` | 1 | 1 |
| `[1,2]` | `[0,1]` | 1 | `[2,1]` | 5 | 6 |
| `[1,2,1]` | `[1,2]` | 1 | `[2,2,1]` | 9 | 15 |

Reading after the increment adds an extra two per affected start. Summing the current endpoints counts each subarray exactly once.

## Use two Fenwick trees for the linear part

Let `d[j] = c[j] − c[j−1]` with a zero predecessor. Adding `v` on inclusive `[l,r]` changes `d[l]` by `v` and `d[r+1]` by `−v` if that slot exists. Maintain Fenwick trees for `d[j]` and `j × d[j]`. Each difference contributes to `t − j + 1` positions up to `t`, hence

```text
prefix(t) = (t + 1) * sumD(t) - sumWeightedD(t)
sum(l,r) = prefix(r) - prefix(l - 1)
```

Use `prefix(−1) = 0`. Keep zero-based public coordinates and hide any internal shift. See [range indexes](../structures/range-queries.md) for the update contract.

Initializing two zero arrays takes `O(n)`. Each endpoint needs two prefix traversals and at most two boundary updates. With one-based indices, a prefix step subtracts the lowest set bit's value from the index. An update adds that value, moving the lowest set bit to a higher position. For example, updating index 3 advances from binary `011` to `100`. Total time is `O(n log(n + 1))` with expected constant-time last-position lookup. Peak scratch is `O(n + u)` for the trees and `u` distinct keys. A dense table of width `R` costs `O(R)` initialization and space. Coordinate compression adds sorting and a rank lookup or mapping pass. Only one answer is returned.

For `n = 100,000` the all-distinct total is `n(n + 1)²(n + 2)/12`, close to the signed 64-bit limit. The numerator already overflows that type. Bound intermediates separately. Use a wider type or reduce the running totals when the contract asks for a residue.

## Know when the reduction stops

For uniform addition `v`, the delta is `2v × oldSum + v² × length`. Cubes also need the previous squared sum. Arbitrary coefficients, assignments or per-range squared-sum queries can require a richer index. A scalar for the whole endpoint cannot answer arbitrary subranges.

**Verify** [the executable range example](../../tests/test_algorithms.py) against enumeration for empty, repeated, distinct and alternating inputs. Check the last boundary and updates starting at zero.
