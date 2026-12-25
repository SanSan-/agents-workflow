# Sweep changes and verify continuous motion

Use this when geometry is constant between events or endpoint checks can miss an intermediate collision.

## Charge each slab once

For rectangle union, use events at left and right edges. Compress vertical endpoints but retain each original gap length. A segment tree stores a cover count and covered length for each interval.

```text
for x in increasing event coordinates:
    area += covered_length * (x - previous_x)
    apply all opens and closes at x
    previous_x = x
```

Initialize `previous_x` at the first event and return zero for an empty input. A positive cover count owns the node's entire geometric length. At zero count, use child lengths or zero at a leaf. Never use the number of compressed ranks as a physical distance.

Sorting `2n` events and updating `O(log n)` nodes per event costs `O(n log n)` time. Endpoints, events, and the tree use `O(n)` space. For a bounded dense grid with deferred reads, four signed corner updates followed by two prefix scans can cost `O(n + rows × columns)` time and `O(rows × columns)` space instead.

## Test the whole motion

Reject objects whose projected intervals cannot meet. For rotation about a fixed axis, height along the axis and distance from it are invariant for each point. Use these as necessary tests. If contact is possible, verify the swept arc, including its interior. Points at the ends of a half circle can both be clear while an obstacle lies at the top of the arc.

**DO** specify whether touching counts. Use exact orientation or squared-distance predicates when their range is safe. Check overflow before multiplication and preserve the target tolerance.

**Fallback.** An overlapping bounding box only identifies candidates. Retain an exact narrow-phase test for them. Check coincident centers, degenerate rectangles, simultaneous starts and ends, containment, and one interior-only collision.
