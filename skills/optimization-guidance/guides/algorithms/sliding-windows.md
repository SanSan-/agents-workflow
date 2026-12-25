# Move a window without rebuilding its contents

Use this for overlapping intervals, two moving boundaries, and swaps that replace elements of a fixed window. For repeated lookahead, [count the advances of every inner cursor](avoid-prefix-rescans.md).

## Prove the boundary moves in one direction

For nonnegative values, extending the right endpoint cannot decrease a sum. For a nonnegative upper limit, advance the left endpoint until the sum is within the limit. For a negative limit there is no feasible window of nonnegative values. Each endpoint advances at most `n` times, so constant-time insertions and removals yield `O(n)` time and constant extra state for a sum.

For `[5, −4]` and limit 2, removing 5 immediately loses the valid two-element window. With signed data, examine [prefix conditions](prefix-queries.md) or an ordered index. If earliest or latest prefix positions suffice, skip the window entirely.

## Reuse one window method

To count nonempty subarrays of a nonnegative `int[]` with sum exactly k, subtract the count below k from the count at most k. Both counts use the same invariant and differ only in the limit. Keep the window in one method. Each call owns its cursors.

```java
static long countExact(int[] nums, int k) {
    if (k < 0) return 0;
    return atMost(nums, k) - atMost(nums, k - 1);
}

private static long atMost(int[] nums, int limit) {
    if (limit < 0) return 0;
    long sum = 0, res = 0;
    int left = 0;
    for (int right = 0; right < nums.length; ++right) {
        sum += nums[right];
        while (sum > limit) {
            sum -= nums[left];
            ++left;
        }
        res += right - left + 1;
    }
    return res;
}
```

After shrinking, every start from `left` through `right` is valid. Every earlier start already exceeded the limit and extending the window cannot lower its sum. For `[0, 1, 0]` the two counts at limits 1 and 0 are 6 and 2, so four subarrays sum to 1. The negative-limit guard covers the second call for k = 0. Both calls together move each cursor at most 2n positions, so time is O(n). The calls run sequentially with constant extra space. A `long` holds both the running sum and the count, which can reach n(n + 1) / 2 for all zeros.

## Replace membership instead of simulating swaps

For at most `k` independent swaps, every removed element can trade with any outside element. Let `a` be inside values in ascending order and `b` outside values in descending order.

```python
def improved_sum(inside, outside, k):
    low = sorted(inside)
    high = sorted(outside, reverse=True)
    limit = min(k, len(low), len(high))
    return sum(low) + sum(max(0, high[i] - low[i]) for i in range(limit))
```

For a fixed count, exchanging any larger removal for a smaller one cannot reduce the result. Apply the dual argument outside. The gains decrease with rank. Stop at the first nonpositive gain, or binary-search the last positive one using [rank queries](../structures/rank-sums.md).

The example costs `O(n log n)` time and `O(n)` space for `n` total items. Across windows, maintain inside frequencies and sums. Derive outside values as total minus inside. Charge for moving the cutoff too. Monotonicity within a window does not guarantee it moves one way across windows.

**Fallback.** Exactly `k` swaps can require losses. Distance restrictions, pairing costs, or reuse restrictions can invalidate the greedy pairing. Check duplicates, an empty outside set, and all-negative gains against enumeration.
