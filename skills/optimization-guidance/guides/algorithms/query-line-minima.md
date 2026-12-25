# Replace a scan of linear scores with an envelope

Use this when each state or request chooses the smallest of many expressions of the form `m × x + b`. The lower envelope is the minimum of these lines at each coordinate.

## Separate a query from its predecessors

For a transition `dp[i] = min over j < i of dp[j] + (x[i] − x[j])² + fee`, expand the square. Each previous state supplies slope `−2x[j]` and intercept `dp[j] + x[j]²`. Query at `x[i]` and add `x[i]² + fee`. Insert state `i` only after answering. Inserting first would allow a self-transition.

For nondecreasing integer coordinates, slopes arrive in nonincreasing order and queries move right. The following computes the final value with `dp[0] = 0` for a nonempty sequence. It returns only the minimum value.

```python
from collections import deque

def quadratic_path(x, fee):
    hull = deque([(-2 * x[0], x[0] ** 2)])
    value = 0
    for i in range(1, len(x)):
        pos = x[i]
        if pos < x[i - 1]:
            raise ValueError("Unordered coordinates")
        while len(hull) >= 2:
            m, b = hull[0]
            u, v = hull[1]
            if m * pos + b < u * pos + v:
                break
            hull.popleft()
        m, b = hull[0]
        value = m * pos + b + pos * pos + fee
        slope = -2 * pos
        offset = value + pos * pos
        if hull[-1][0] == slope:
            if hull[-1][1] <= offset:
                continue
            hull.pop()
        while len(hull) >= 2:
            m, b = hull[-2]
            u, v = hull[-1]
            if (v - b) * (u - slope) < (offset - v) * (m - u):
                break
            hull.pop()
        hull.append((slope, offset))
    return value
```

At the front, the next line with smaller slope stays at least as good to the right once it wins. At the back, slopes `m > u > s` have positive differences. The middle line can win strictly only if its intersection with the first comes before its intersection with the last. Cross multiplication tests that ordering without division. For equal slopes keep the lower intercept. If ties must select a particular source, compare identifiers consistently and retain lines needed at equal intersections.

For `x = [0,2,5]` and fee 1, going directly costs 26. The intermediate state costs 5 and reaches the last point for `5 + 9 + 1 = 15`. Each line enters once and leaves at most once, so total work is `O(n)` with fixed-cost arithmetic and the deque stores `O(n)` lines. Bound the cross products separately from the final answer.

## When either order fails

For arbitrary insertion and query order with `d` known distinct query coordinates, sort and deduplicate those coordinates. A Li Chao tree can hold a line at each node over a contiguous range of ranks.

```text
insert candidate into a node covering inclusive ranks [l,r]:
    store it and stop if this node is empty
    mid = floor((l + r) / 2)
    retain the cheaper line at x[mid] and call the other line the loser
    if l == r: stop
    if the loser wins at x[l]: insert it into [l,mid]
    else if the loser wins at x[r]: insert it into [mid+1,r]
```

Two distinct affine functions exchange order at most once. The loser can improve only one side. A query checks every stored line along its root-to-leaf path at the **actual coordinate**. Sorting `q` query positions costs `O(q log(q + 1))` comparisons, the array tree stores `O(d)` lines, and an insertion or query visits `O(log(d + 1))` nodes. Include the query list if retained. A known integer domain also permits an implicit tree.

**Fallback.** Do not delete a front line if queries can move left. At `x = 2`, `y = 1` beats `y = x`, but at `x = 0` the discarded line would win again. Expirations, restricted line domains or multiple crossings need different maintenance. Compare against every predecessor on duplicate, decreasing, negative and extreme inputs.

See the [USACO Guide on ordered slopes](https://usaco.guide/plat/convex-hull-trick?lang=cpp) and the [CP-Algorithms description of Li Chao trees](https://cp-algorithms.com/geometry/convex_hull_trick.html).
