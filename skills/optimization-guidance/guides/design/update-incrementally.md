# Update only affected results

Use this when a new event, correction, or deletion causes a full rescan of existing data or a rebuild of pair candidates. For mutable streams, [separate provisional revisions from advances](revise-series.md). Count [copies of shared history](../systems/share-event-history.md) after the update.

## Separate generation from scoring

Give each derived value a dependency set. For an append at position `j`, pairs of old inputs still identify the same candidates if both endpoints are immutable. A score that depends on the entire history may change.

```python
def append_pairs(items, item, emit):
    for previous in items:
        emit(previous, item)
    items.append(item)
```

With constant-time emission, the append creates `j` pairs. Across `n` items this produces exactly `n(n − 1)/2` pairs. Rebuilding every pair on every append would produce `n(n − 1)(n + 1)/6`. The loop uses constant extra state beyond history. Keeping every pair still costs quadratic space.

## Check the next stage

- **DO** update a running maximum if old scores stay fixed and candidates never expire. With ties, retain the metadata needed by the tie rule.
- **DO** index the affected candidates when a correction can change a small identifiable set. Include the reverse index in the memory budget.
- **DON'T** conclude the whole pipeline is quadratic from generation alone. Scanning `j` records for each of `j` new candidates, or updating each old pair once, still costs `Θ(j²)` per append and `Θ(n³)` overall.

For a line defined by two samples, a new sample can invalidate an old line even when both endpoints stay fixed. Look for a range summary, an ordered envelope, or a bound on which lines can change status. Prove each discarded candidate can never win under the permitted future updates. For one-sided permanent violations, [maintain the surviving candidates in order](invalidate-candidates.md).

## Fall back to a consistent snapshot

If a deletion invalidates the running maximum and no replacement was retained, rebuild the affected region. For a late event, restore a checkpoint preceding the earliest affected dependency and replay in the original order. Publish only complete versions.

**Verify** against a full recomputation after every prefix, duplicate, correction, expiration, and restart. Compare candidate sets, ties, scores, and the final selection. Check floating-point tolerance and ordering separately.
