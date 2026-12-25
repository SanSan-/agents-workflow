# Invalidate dominated candidates as observations arrive

Use this when each append can permanently disqualify earlier candidates and the invalidation condition has an order.

## Find the order that makes deletion permanent

Suppose observations have strictly increasing coordinates `x`. A pair `(i,j)` defines a line. It remains valid until a later point `k > j` lies strictly above that line. This condition concerns observations **after** the second endpoint. It imposes no condition on points between the endpoints.

For each fixed `i`, the slope to `k` must exceed the slope to `j` to break the pair. Both denominators are positive. Compare cross products to preserve equality. Maintain one stack per starting point with surviving slopes in nonincreasing order.

```python
def append_observation(points, stacks, x, y):
    j = len(points)
    if j and x <= points[-1][0]:
        raise ValueError("Coordinates must increase")
    for i, (x0, y0) in enumerate(points):
        stack = stacks[i]
        while stack:
            x1, y1 = points[stack[-1]]
            if (y - y0) * (x1 - x0) <= (y1 - y0) * (x - x0):
                break
            stack.pop()
        stack.append(j)
    points.append((x, y))
    stacks.append([])
```

Start with two empty lists. A new slope removes a suffix of the stack. Every survivor has slope at least as large as the new one. Equal slopes stay because only strict crossings invalidate a pair. The example uses integer coordinates and exact products. Bound the intermediates in a fixed-width language.

## Separate updates, scoring, and output

Each of `n(n − 1)/2` pairs is pushed once and popped at most once. The outer visits sum to the same number, so maintaining validity costs `Θ(n²)` total operations. A single append can remove many pairs. Collinear points retain every pair and require `Θ(n²)` storage. Returning all survivors after every append can still cost `Θ(n³)` output. A score that changes even for surviving pairs needs its own update rule.

## Fallback and verification

A rule involving both sides of the line, an intervening point, an expiring blocker, or a corrected history needs a new proof. Recompute from an unaffected checkpoint if deleted pairs can become valid again. Test collinear points, a new high point removing many pairs, negative slopes, and equal timestamps against direct enumeration after each append.
