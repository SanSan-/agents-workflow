# Buffer I/O without retaining the entire result

Use this for high-volume parsing, formatting, copying, or pipelines whose intermediate data exceeds memory.

## Keep adapters separate

Define the encoding, input grammar, whitespace, numeric bounds, output order, and error behavior. Isolate parsing and formatting from the computation. A caller that already passes values needs no extra byte conversion. Preserve explicit requests to leave I/O unchanged.

Read and write bounded blocks. Carry incomplete records across reads. Distinguish an empty final read from a truncated record. For sorted data larger than memory, budget for sorted runs, merge buffers, file handles, and each complete reread.

## Avoid a copy when formatting dominates

For a nonnegative integer and a buffer with enough capacity, reserve the exact width and fill from the end. This example deliberately counts digits with integer divisions to show the invariant.

```python
def write_unsigned(buffer, offset, value):
    width = 1
    rest = value
    while rest >= 10:
        rest //= 10
        width += 1
    end = offset + width
    if end > len(buffer):
        raise BufferError
    for i in range(end - 1, offset - 1, -1):
        value, digit = divmod(value, 10)
        buffer[i] = 48 + digit
    return end
```

For positive `x` and `b = floor(log₂ x)`, `2^b ≤ x < 2^(b+1)`. The decimal logarithm spans less than one unit. A table of exact decimal widths of `2^b` therefore needs at most one correction by comparison with the next power of ten. Handle zero separately. Guard the highest power and the minimum signed value before converting a magnitude. Try digit-pair tables only after measuring.

**Cost.** For `T` bytes consumed or emitted, a bounded parser or formatter can use `O(T)` work and `O(buffer size + largest unfinished record)` storage. Counting width can add a pass. Buffering reduces calls and copying, while the output bytes remain mandatory.

**Fallback.** Prefer the existing formatter when encodings, signed limits, or low volume make specialization unprofitable. Verify identical bytes at powers of ten, exact remaining capacity, every split point of a record, and the final partial flush.
