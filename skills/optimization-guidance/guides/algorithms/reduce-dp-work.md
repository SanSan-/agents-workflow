# Reduce dynamic programming state and transition costs

Use this when a table stores dead rows or each state scans every allowed predecessor.

## Identify the transition before choosing storage

| Repeated work | Property to establish | Candidate |
| --- | --- | --- |
| Test every split | The minimizing split moves only forward, or neighboring intervals bound it | [Partition and interval DP](optimize-partitions.md) |
| Compare every predecessor at each coordinate | A common term plus a linear score per predecessor | [Line envelopes](query-line-minima.md) |
| Scan Boolean capacities | One shift applies to all reachable sums | [Packed reachability](pack-reachability.md) |
| Repeat an entire row for each allowed count | A penalty can recover the requested optimum exactly | [Penalty search](search-penalties.md) |

## Keep the live dependencies

Write the recurrence and identify the last read of every state. A longest common subsequence value needs the previous row, current left neighbor, and previous diagonal. With the shorter input across columns, rolling rows reduce working storage from `O(nm)` to `O(min(n,m))`. The `nm` pairs still cost `Θ(nm)` time. Reconstructing a sequence may require checkpoints or recomputation.

For a positive weight used at most once, scan capacity downward.

```python
def add_once(dp, weight, value):
    for capacity in range(len(dp) - 1, weight - 1, -1):
        dp[capacity] = max(dp[capacity], dp[capacity - weight] + value)
```

A forward scan can reuse the item just added. A single item of weight 2 and value 3 would yield 6 at capacity 4. For exact fill, mark unreachable capacities explicitly.

## Factor a transition

If `dp[i] = max(dp[j] + P[i] − P[j])` for `i − R ≤ j ≤ i − L` and `1 ≤ L ≤ R`, maintain the maximum of `dp[j] − P[j]`.

1. Insert the newly eligible `j = i − L` if reachable. Remove dominated entries from the back of a decreasing deque.
2. Evict indices below `i − R` from the front.
3. Add `P[i]` to the front value if the deque is nonempty.

Every eligible index enters and leaves once. This replaces `O(n(R − L + 1))` work with `O(n)`. The deque holds at most `R − L + 2` entries during insertion. Include arrays for prefixes, pending states, and reconstruction in the space bound.

For at most `m` non-overlapping segments of lengths `L…R`, take candidates from the previous count layer. Also compare the value at `i − 1` in the current layer to allow skipping a position. One deque pass per layer costs `O(nm)` time and `O(n)` working space for two layers, prefixes and the deque. If `m ≥ floor(n/L)`, the limit cannot bind. Try removing the count dimension. Distinguish an empty selection from a required nonempty one when all rewards are negative.

**Fallback.** A predecessor-dependent penalty can reverse dominance later. Retain the direct recurrence until an ordered structure or a different factorization is justified. For a count dimension also test [penalty search](search-penalties.md).

**Verify** against the full table for equal scores, impossible fills, a single legal predecessor, and ties that affect the reconstructed answer.
