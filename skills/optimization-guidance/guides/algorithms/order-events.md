# Sort only the keys that determine the result

Use this when many queries share one ordering or a comparator repeatedly constructs temporary objects.

## Merge requests into a single sweep

If queries and records share a threshold, sort both streams and retain the original query positions. Advance the record cursor once, adding each contribution to a summary. For an inclusive threshold, admit equal records before answering.

```python
def counts_at_most(values, thresholds):
    ordered = sorted(values)
    result = [0] * len(thresholds)
    pos = 0
    for limit, index in sorted((limit, i) for i, limit in enumerate(thresholds)):
        while pos < len(ordered) and ordered[pos] <= limit:
            pos += 1
        result[index] = pos
    return result
```

Two sorts cost `O(n log n + q log q)` comparisons. The sweep makes at most `n + q` advances. Copies and results take `O(n + q)` space. With ready ordered streams, skip sorting. With a few online queries, binary search may cost less.

## Pick a key representation

- **DO** count directly for a small range `R` if `O(n + R)` time and `O(R)` counters fit. Coarse high-bit buckets can establish bounds. Resolve ambiguous buckets exactly.
- **DO** consider stable radix passes for fixed-width integers. Each of `p` passes reads `n` keys and initializes `B` buckets, giving `O(p(n + B))` time with `O(n + B)` scratch. Account for signed ordering and buffer copies.
- **DON'T** order decimal strings by their first digit alone. For maximal concatenation, place `a` before `b` when `ab > ba`. The surrounding string is unchanged by an adjacent swap. For nonempty blocks this order agrees with their infinite repetitions. Compare virtual concatenations to avoid allocations. The comparison may inspect `|a| + |b|` characters.

**Verify** identical keys, already sorted data, reversed data, signed extrema, and ties. For example, `9` before `91` yields `991`. Preserve original order whenever it is observable.

## Compute an expensive key once per ordering

A comparison sort may call a priority function twice per comparison. If the function walks a history of length `h`, `c` comparisons cost `O(ch + c)` for fixed-size comparisons. Freeze the inputs for this ordering, compute one key per entry, and sort the entries using those keys. For stable ascending order with deterministic ties, a stored pair of priority and original position suffices.

For example, priorities `[7, 2, 7]` produce positions `[1, 0, 2]`. Preserve an existing tie rule before using the position. With `n` entries this costs `O(nh + n + c)` time and `O(n)` additional fixed-size keys plus sort scratch. If all priorities use a common prefix, try summarizing it once before evaluating the keys. If one winner suffices, compare a linear selection with sorting. If the key is cheap, the extra storage may dominate.

Capture the clock and other changing inputs once only when the contract defines a single ordering instant. If admitting one item alters the priority of the others, recompute affected keys before the next choice. A snapshot for one sort cannot replace sequential decisions. Verify [one key evaluation per entry, ties and a changed priority](../../tests/test_algorithms.py) across two orderings.
