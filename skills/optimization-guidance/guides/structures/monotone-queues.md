# Maintain extrema with stacks and deques

Use this for next greater values, sliding maxima, or a queue that must report a minimum or maximum cheaply.

## Keep only candidates that can win

For a window maximum, store indices in increasing position and nonincreasing value order. A newer equal value survives longer. The example returns values only, so it can discard the older index on a tie.

```python
from collections import deque

def maxima(values, width):
    pending = deque()
    for i, value in enumerate(values):
        while pending and pending[0] <= i - width:
            pending.popleft()
        while pending and values[pending[-1]] <= value:
            pending.pop()
        pending.append(i)
        if i + 1 >= width:
            yield values[pending[0]]
```

If the earliest maximum must win, change `<= value` to `< value` and use `yield pending[0]`. Indices of equal values stay in arrival order. For `[5,5,1]` with width 2, the winning indices are 0 and then 1. Discarding the second 5 would incorrectly report a maximum of 1 for the second window.

Require a positive width. Each index enters once and leaves at most once, giving `O(n)` total work and `O(width)` indices. One insertion can still evict an entire window.

## Choose the right ordering

- For the next greater element, resolve pending indices from the top of a stack when a greater value arrives. For contributions of duplicate extrema, use a strict boundary on one side and a non-strict boundary on the other to assign every interval once.
- For a stack with both extrema, push the value and its running minimum and maximum. Each operation costs constant time using reserved capacity.
- For a queue with extrema, use two such stacks. Push to the input stack. Transfer only when the output stack is empty. Combine the extrema of all nonempty stacks. Handle an empty queue according to its contract. Every value crosses once, giving amortized constant operations and linear storage.

**Fallback.** Arbitrary deletion can invalidate the dominance proof. Use indexed counts or a heap with an explicit deletion policy. Check width one, all equal values, increasing then decreasing input, and repeated transfers.
