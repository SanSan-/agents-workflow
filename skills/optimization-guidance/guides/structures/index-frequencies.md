# Index keys by the information each query needs

Use this when membership, counts, positions, or repeated table initialization dominate a loop.

## Store the smallest sufficient answer

If the caller tests existence, one bit per key may suffice. For a longest interval, the earliest position can be more useful than a count. For deletions, membership alone loses multiplicity.

| Keys | First candidate | Cost |
| --- | --- | --- |
| Small dense domain of width `R` | Primitive array with a checked offset | Constant access, `O(R)` initialization and space |
| Many sparse passes over that domain | Generation stamp or list of touched indices | A second array costs `O(R)`, work per pass follows touched keys |
| Known keys with ordered queries | Sort unique coordinates and use ranks | `O(n log n)` comparison work and up to `O(n)` scratch. A lookup by binary search costs `O(log(d + 1))` for `d` distinct keys. |
| Unknown keys arriving online | Hash table with exact equality | Expected constant lookup under suitable hashing, `O(d)` entries plus capacity and key bytes |

```text
if stamp[index] differs from current_generation:
    stamp[index] = current_generation
    frequency[index] = 0
frequency[index] += 1
```

Initialize stamps to a value different from the first generation. Clear before a generation value is reused. Use separate storage or synchronization for concurrent writers.

## Optimize whole groups

To remove one distinct key, every occurrence must go. With equal per-record removal costs, remove the smallest positive frequencies first. Sorting `d` counters costs `O(d log d)` time. A histogram of frequencies up to `n` takes `O(n + d)` time and `O(n)` extra space. For a tiny fixed alphabet sorting a few counters is often cheaper than clearing that array.

**Fallback.** Different removal prices require total group costs. Carry key identity when reconstructing output. Check equal counts, a single enormous key, duplicates, and an empty table. Never treat a fingerprint as a unique key without a collision policy.
