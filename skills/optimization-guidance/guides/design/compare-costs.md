# Compare the full cost of two designs

Use this when choosing an algorithm, reviewing a fix, or deciding whether an index will pay for itself.

## Find the repeated operation

An append handler that scans the current history once costs `1 + 2 + … + n = n(n + 1)/2` visits over `n` appends. Two nested loops sharing a forward-only cursor may visit only `2n` entries. Count actual advances, expansions, comparisons, bytes copied, and external calls.

| Current work | Try first | Required property |
| --- | --- | --- |
| Compare every pair | Aggregate by key, sort and sweep, or update a frontier | Equivalent pairs have the same contribution |
| Sort to pick one rank | Partition or maintain a bounded heap | The caller only needs a rank or a subset |
| Scan every integer to find divisors | Pair each divisor with its quotient up to the square root | Positive integers, count a square root once |
| Scan ordered data for a boundary | Binary search in `O(log n)` | Monotone predicate and efficient random access |
| Walk a tree for the same summary | Maintain the summary on writes | All mutations can update or invalidate it |
| Do constant work on every call | Batch, deduplicate or hoist invariant work | Order, multiplicity and side effects survive |

If changes compete, [estimate the removable share](prioritize-work.md) and recompute the longest dependency chain. A shorter concurrent branch can leave completion time unchanged.

## Work out the crossover

An index costs `P` to build, `U` in extra maintenance over its lifetime, and `B` per lookup. A direct lookup costs `A`. For `q` lookups compare `P + U + qB` with `qA`. If `A > B`, use the index for time savings when `q > (P + U)/(A − B)`. With `P = 900`, `U = 100`, `A = 12`, and `B = 2` in equal units, 100 queries tie. The 101st pays for the index.

**Memory.** Include input, output, live working state, old and new indexes during replacement, and per-call scratch times peak concurrency. Count shared data once. Separate retained capacity from bytes allocated over time.

## When to keep a scan

An exact sum of arbitrary fresh values needs every value. Changing an unread value changes the result. Fuse independent summaries into that pass. If all pairs must be emitted explicitly, there are `n(n − 1)/2` outputs. Streaming can remove quadratic storage. An aggregate over pairs may still be much cheaper.

**Verify** the single-call, repeated-call, update-heavy, and memory-limited cases. Report worst-case, expected, and amortized costs under their actual assumptions.
