# Reduce memory traffic in repeated scans

Use this when repeated work is already near the required operation count and profiling points to data movement or dependent memory access.

## Identify the bytes a pass uses

Suppose a scan reads one 8-byte score from each of a million 64-byte records. Only 8 MB of scores are useful. With aligned records, 64-byte cache lines, cold sequential access and one record per line, the scan touches about 64 MB of lines. A contiguous score array touches about 8 MB. This eightfold difference in line payload sets a hypothesis. It says nothing by itself about elapsed time.

- If the same fields are consumed together, keep them near one another. If repeated scans read a narrow field, compare a separate array for that field. Include gathering costs for callers needing full records.
- If a traversal follows one pointer at a time, the next address depends on the previous load. Dense integer IDs can reduce metadata and enable compact adjacency tables. Check that remapping preserves stable external IDs.
- For a new layout, count conversion time, maintenance and peak coexistence with the old representation. A one-time pass to extract scores can cost more than the only query.

For Java, a reference array does not guarantee adjacent objects. Inspect actual layouts on the target VM with a suitable tool such as [Java Object Layout](https://github.com/openjdk/jol). Relate the payload calculation to [allocation and lifetime](reduce-java-allocations.md).

## Reuse a working set before moving on

A row-major matrix transpose reads contiguous source elements but writes with a stride. Process rectangles small enough to revisit destination lines before they are evicted. Here both arrays are flat, distinct and large enough. The tile size is positive.

```python
def transpose_tiles(src, dst, rows, cols, tile):
    for top in range(0, rows, tile):
        for left in range(0, cols, tile):
            bottom = min(top + tile, rows)
            right = min(left + tile, cols)
            for i in range(top, bottom):
                for j in range(left, right):
                    dst[j * rows + i] = src[i * cols + j]
```

Each cell is read and written once. For nonempty dimensions the work is `Θ(rows × cols)` with constant auxiliary loop state and a full destination. For packed 8-byte elements a pair of 32-by-32 tiles contains 16 KiB of element payload. The Python example shows indexing only. Its list slots and objects have different physical sizes. Real line traffic depends on stride, alignment, cache conflicts, write allocation, and other active workers.

**Fallback.** Try consuming the original layout or exposing a transposed view if an entire copy is avoidable. Keep a simple direct pass for small data. Test rectangular shapes, incomplete tiles, zero dimensions, one-column inputs, and data above and below the expected cache capacity. Check output before timing. Include conversion and downstream passes.

See [Abseil on memory indirections](https://abseil.io/fast/83) and Algorithmica on [data layout](https://en.algorithmica.org/hpc/cpu-cache/aos-soa/) and [locality](https://en.algorithmica.org/hpc/external-memory/locality/).
