# Replace the last sample without advancing a series

Use this when a provisional sample changes repeatedly, an earlier value is corrected or a window advances. Identify the unit of change before choosing a rolling aggregate.

## Classify an arrival before mutating state

Separate the series identity and configuration from the logical position, revision and finality of an observation. If two independent events can share a timestamp, include a sequence or event ID. Specify how revisions and finality are ordered. Reject a conflicting payload under an identical version. A retry of an event with side effects also needs the original outcome.

| Arrival | Action | Failure to prevent |
| --- | --- | --- |
| Same position, identical version and content | Reuse the published result | Counting a retry twice |
| Older revision | Follow the source's stale-event rule | Moving the visible version backwards |
| Newer revision of the open tail | Replace that slot and its dependents | Expiring the oldest member twice |
| Confirmation with unchanged value | Apply the confirmation transition once | Skipping work that runs only on confirmation |
| Next position | Advance once if the previous position may close | Silently closing an incomplete interval |
| Correction before the tail | Invalidate dependent results from the first affected position | Publishing a fresh tail over a stale prefix |
| Missing positions | Fetch the missing span, pause, or apply the specified gap rule | Treating absence as a zero |

Use a single writer per key or validate the input version again at publication. Keep the last complete version available until all dependent fields agree. Reject out-of-date fills as in [cache sharing](../systems/share-cache-loads.md). Track configuration changes and evict inactive keys under a byte budget.

## Select an update that preserves the formula

For a width-three sum, start with `[2,5,7]` and sum `14`. Replacing `7` by `9` adds `9 − 7` and gives `16`. After confirmation, appending `4` evicts `2` and gives `18`. Subtract only on actual eviction. A correction at position `j` affects trailing sums ending at `j` through `j + width − 1`, clipped to materialized positions. Any downstream recurrence can extend that range.

For smoothing `y = (previous + sample)/2`, keep the state **before** the open sample. With committed value `10` and provisional input `14` the preview is `12`. Revising the input to `18` gives `14` from the committed value. Feeding the preview back produces `15`. A correction to an older input may change every later value. Restore a valid checkpoint strictly before the change and replay through the tail. Publish historical corrections separately from decisions already emitted.

For extrema, a provisional maximum may have evicted smaller values from a monotone deque. Replacing it by a smaller sample cannot restore them. Keep the provisional value separate from committed candidates or rebuild from retained inputs. Use the same tie, warmup, precision and missing-value rules as the reference.

## Prove the prefix remains reusable

A length check cannot detect `[2,5,7] → [3,5,9]`. A one-slot patch would leave the first value stale. Require a trusted change boundary tied to the exact previous version, series, schema, alignment and dependency set. If the prefix moves, an earlier correction arrives or a base version is missing, repair from the earliest proven boundary or reload the full window. Do not infer a bounded dependency for a recursive result from a bounded change to its raw input.

For a private mutable array of width `w` and a trustworthy changed suffix of size `d`, constant-time metadata validation plus copying the suffix costs `O(1 + d)` with constant scratch. Scanning the prefix to establish equality or cloning the whole destination still costs `O(w)`. With `h` full rebuilds across `n` arrivals, charge `O(n + Σ d + hw)` for fixed-cost changes and separate any refetches. If readers hold the old array, publish a new immutable version or use shared pages. Reusing a private buffer is safe only after its last reader releases it.

## Check arithmetic after a rewrite

For population variance, the average of squares minus the squared mean is exact over the reals. With binary64 values `2³⁰ − 1` and `2³⁰ + 1`, the mean is `2³⁰`. The average of rounded squares can equal `2⁶⁰`, giving zero variance. Squaring the deviations `−1` and `1` gives the correct result `1`. Clamping a negative answer cannot fix this loss.

Compare against an independent centered calculation on large offsets, nearly constant values, alternating updates and long runs of corrections. Preserve missing-value and signed-zero behavior when observable. If a rolling formula drifts beyond the permitted error, use a stable recurrence with a verified reset rule or recompute the affected window. A reset of width `w` every `b` arrivals adds `O(w/b)` amortized work per arrival and `O(w)` work on a reset. Check the worst individual delay as well.

## Count the full path

For `K` active series of width `w`, rings require `O(Kw)` slots. Eager initialization touches those slots. From a ready ring, `n` arrivals with fixed-size keys, expected constant lookup and constant-time replacement or advance cost `O(n)` before repairs. Add the sum of replay lengths times the step cost, missing-data calls and bytes, checkpoint storage and the peak overlap of old and new versions. A full copy on every arrival adds `O(nw)` work even when the aggregate update is constant. See [shared history](../systems/share-event-history.md).

If each of `n` corrections changes the first input of a length-`n` recurrence, repeated replay can be quadratic. Combine corrections only when intermediate outputs are unobservable. For a final value with composable affine transitions, compare a tree of composed functions. It cannot eliminate required publication of every changed value. Reordered floating-point operations need a separate error check.

**Verify** [the rolling results against a fresh calculation](../../tests/test_history.py). Include duplicate delivery, stale versions, a gap, a correction after eviction, a configuration change and two interleaved keys. Count values actually replayed or copied.
