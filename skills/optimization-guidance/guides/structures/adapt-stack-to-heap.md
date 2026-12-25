# Switch from a stack to a heap when order breaks

Use this when active intervals usually expire in nested order but occasional crossings require a general priority queue.

## Exploit nested lifetimes

Process starts in order. With a stack of strictly increasing priorities and decreasing expiry times, the top is the current maximum and it expires first. Discard an incoming interval only when another interval dominates its priority throughout its remaining lifetime, including the tie rule.

Consider three active intervals with these pairs of priority and end time.

```text
A = (4, 12)
B = (8,  7)
C = (6, 10)
```

After A and B, B wins until time 7. C is lower than B but survives it. Dropping C would incorrectly expose A at time 7.

## Transfer live state

1. Resolve expirations and starts at equal coordinates according to the interval contract. Emit one result per coordinate after processing the entire group.
2. At the first conflict, preserve every undominated candidate, including C. Build a heap bottom-up. Reversal alone works only when every resulting parent dominates its children.
3. Pop expired roots before reporting a winner. Resume the stack path once there are no conflicting live records. Empty state is a simple safe point.

**Time.** For `s` stack operations, a transfer of `k` entries, and `r` heap operations with peak physical size `H`, charge `O(s + k + r log(H + 1))`. Stack entries leave once. Linear heap construction follows by summing nodes per height times the work at that height. Include sorting and sum all transfers across restarts.

**Memory.** A heap with delayed expiry can retain buried obsolete entries. Budget for physical size. Reuse a consumed input prefix only when the write cursor stays behind unread input and no caller needs the original values.

**Verify** no crossings, a conflict at the last start, equal expiry, and many stale entries under one long-lived maximum. Compare every output change with a general heap implementation.
