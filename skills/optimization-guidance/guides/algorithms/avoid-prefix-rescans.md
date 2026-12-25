# Stop scanning the same prefix inside a linear pass

Use this when two pointers move forward but a helper, lookahead, slice, or normalization pass starts over. Give **each cursor** its own bound, including the ones inside library calls.

## Find the reset

Count subarrays with exactly one odd number in `m` even values, one odd value, then `m` even values. For each of the last `m + 1` right endpoints, there are `m + 1` starts. A helper that starts again at the left boundary to find the first odd makes `m(m + 1)` advances over even values. Both outer cursors can still be monotone.

For a general target `k > 0`, remember the number of valid starts. On a new odd value, discard the previous count. Advance the left cursor through the first odd while there are exactly `k` odds. Each advance consumes one valid start, including the start at that first odd. Afterward the remaining window contains fewer than `k` odds. Appending an even value preserves exactly the starts just counted.

```text
left = odds = choices = total = 0
for each right endpoint:
    if the new value is odd:
        increment odds
        choices = 0
    while odds == k:
        increment choices
        subtract the parity of values[left] from odds
        advance left
    add choices to total
```

For `[2,2,1,2,2]` the contributions are `0,0,3,3,3`. For `k = 0` add the current even run length at each step. A negative target has zero answers. Read each right value once and at most `n` left values in total. With a resident array this costs `O(n)` time and constant auxiliary words. The count can reach `n(n + 1)/2`. Use wide arithmetic before multiplication.

For a forward-only stream, retain the last `k + 1` odd positions and use the gap between the kth and preceding odd from the right, with position `−1` before the input. Until `k` odds arrive the contribution is zero. This uses `O(min(n,k) + 1)` words with a growing bounded deque. For signed sums the feasible starts can be disjoint. Use [prefix frequencies](prefix-queries.md) or [another window invariant](sliding-windows.md).

## Apply the same check to text

Suppose the output needs one space between consecutive nonempty tokens. Checking the entire output for a prior token before every write costs the sum of prefix lengths. Retain one flag across chunks. Skip empty tokens, emit a space if the flag is set, emit the token and set the flag. Write to a buffered sink. Rebuilding an immutable string on each append recreates the same cost in copies.

With `t` complete tokens and `b` input and output characters, this takes `O(t + b)` work and one flag beyond the buffers. A tokenizer may need additional state across split characters or tokens. If later input can change an earlier spacing decision, retain the unresolved suffix or use a separate pass. Bound its length before claiming constant space.

**Verify** a long even plateau on each side, no odd values, adjacent odds, a zero target, and empty chunks. [Run the counting and text examples](../../tests/test_algorithms.py) against independent answers and count element reads. A faster clock cannot hide a cursor reset.
