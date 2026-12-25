# Traverse linked data without repeated indexing

Use this when indexed access hides a linear traversal or mutation must preserve aliases and node identity.

## Count pointer advances

Reading position `i` from the head visits `i` links. Repeating that for every position makes `n(n − 1)/2` advances. Keep a cursor, or build an array of references once if subsequent operations genuinely need random access. A cursor uses constant state. The array costs `O(n)` space and becomes stale after structural changes.

## Locate a cycle entry

```python
def cycle_entry(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            slow = head
            while slow is not fast:
                slow = slow.next
                fast = fast.next
            return slow
    return None
```

Once both pointers enter a cycle of length `c`, the faster pointer gains one position per iteration. They meet within `c` iterations. The slow pointer has traveled a multiple of `c` steps at the meeting. Advancing one pointer from the head and the other from that meeting at equal speed therefore puts both at the entry after the prefix length. The algorithm uses linear time and constant extra space.

**DON'T** use equal values as evidence of a repeated node. For destructive reversal, save the next pointer before rewiring, and check whether another caller owns the original shape.

**Fallback.** If the structure can change concurrently, establish a stable traversal contract or read a snapshot. Test an empty list, a self-loop, repeated payloads with distinct nodes, and two lists sharing a tail.
