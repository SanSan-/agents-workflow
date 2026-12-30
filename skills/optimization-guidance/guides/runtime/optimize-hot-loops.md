# Remove repeated work inside a hot loop

Use this before writing Java loops, sharing repeated code, swapping values or choosing bit operations. Check allocations, branches, conversions and copies on the selected path.

## Apply the implementation rules before writing code

Use the same checks for solutions, utilities, templates and article listings. The examples use Java. In other languages preserve the language's own update, type and rounding rules. Treat these choices as coding conventions. A claim of faster execution needs a [measurement](benchmark-java.md).

### Keep updates and shared logic explicit

- In `for` and `while` loops use prefix increments and decrements, including `++i` and `--i`. When the old value is consumed, use it first and then advance the cursor in a separate statement. A forward read uses `int num = nums[i];` followed by `++i;`. A backwards read from an exclusive end decrements the cursor before indexing. Preserve the effect of `continue` on loop updates.
- Apply Don't Repeat Yourself (DRY) to repeated logic. Look for an existing method first. Otherwise extract one named method with the changing limit or direction as an argument. Keep distinct public operations and their contracts. For example, [two window counts](../algorithms/sliding-windows.md#reuse-one-window-method) share insertion, shrinking and counting. If two results use the same state in the same pass, update both together. Extracting a helper alone does not reduce the number of passes.
- Use a named tolerance and [interval width](../algorithms/search-boundaries.md#search-a-real-boundary) for a real-valued binary search.

### Swap independent locations

Use the project's compatible swap helper when available. In this example `swap` exchanges two elements of a `char[]`. Check the actual overload and whether it protects equal indices. For a single array, `left < right` already proves the cells are different. Keep both index updates outside the exchange.

```java
static void swap(char[] chars, int i, int j) {
    if (i == j) return;
    chars[i] ^= chars[j];
    chars[j] ^= chars[i];
    chars[i] ^= chars[j];
}

static void reverse(char[] chars) {
    int left = 0, right = chars.length - 1;
    while (left < right) {
        swap(chars, left, right);
        ++left;
        --right;
    }
}
```

If no compatible helper exists, use the three XOR assignments `a ^= b; b ^= a; a ^= b;` for distinct, independently writable primitive integer or `char` locations of the same type. After the first assignment the first location holds the XOR of the two original values. The second cancels the original second value and the third cancels the original first value. A self-swap would zero the only cell at the first write. Check indices before writing and keep them stable through all three assignments.

Equal values in different cells are safe. For references, including boxed numbers, and for `float` or `double` use a conventional temporary or a matching helper that preserves the values. Do not expose intermediate writes to other threads. One swap costs constant time and space. Reversing n characters uses at most floor(n / 2) swaps and constant extra space.

### Check the word width and rounding

| Operation | Java expression | Conditions to verify |
| --- | --- | --- |
| Multiply by a power of two | `node << 1` or `(long) node << k` | Choose the width before shifting. Bound the product when exact arithmetic is required. |
| Divide by a power of two | `x >>> k` for nonnegative x | For negative x, `>>` rounds down and Java integer division truncates towards zero. Preserve division if those differ. For example, `-3 >> 1` is −2 and `-3 / 2` is −1. |
| Lower midpoint | `(left + right) >>> 1` | For two nonnegative `int` bounds the unsigned sum fits 32 bits, even if the signed sum wraps. Signed intervals need a separate overflow and rounding check. |
| Clear the low k bits | `x & -(1 << k)` for `int` or `x & -(1L << k)` for `long` | The negated power of two has k low zeros and all higher bits set. At k = 0 the value is unchanged. |
| Test parity | `(i & 1) == 0` or `(i & 1) != 0` | Works for both signs. A signed remainder used as a number can be −1, whereas the low bit is always 0 or 1. |

Use shifts only when the distance lies in `[0, width)`. Java masks the distance to five bits for `int` and six for `long`. If clearing the entire word is allowed, handle k = 32 or 64 explicitly by returning zero. Reject other out-of-range counts unless the interface defines different behavior.

```java
static int clearLowBits(int x, int k) {
    if (k < 0 || k > Integer.SIZE) throw new IllegalArgumentException();
    return k == Integer.SIZE ? 0 : x & -(1 << k);
}
```

Each operation takes constant time and space for fixed-width values. Check zero, both signs, the highest bit and full width. For example, clearing three low bits of −3 gives −8. Clearing 32 bits of an `int` gives zero.

### Check every Java division

Inspect the final code, including initial bounds, loop bodies, helpers, index calculations and return values. Find each division by a constant power of two, including compound assignments. Determine the promoted operand type, its **value range at that point**, and the required rounding.

- For a nonnegative integer divided by a representable positive `2^k`, use `x >>> k`. If `0 ≤ lo ≤ hi`, the gap is nonnegative. Write `lo + ((hi - lo) >>> 1)`. To round half of a nonnegative length up, use `n - (n >>> 1)`. This still works at `Integer.MAX_VALUE`.
- If a negative odd input is possible, retain Java integer division when the contract truncates toward zero. For example, `-3 / 2` is `-1`, `-3 >> 1` is `-2`, and `-3 >>> 1` is positive. For floor division by two on signed integers, `x >> 1` gives the required rounding.
- A fractional mean of two `int` values needs `((long) a + b) / 2.0`. Widen before adding. A shift loses the half unit. Keep floating-point calculations, non-power-of-two divisors and formulas in other languages under their own arithmetic rules.

Check the final expression with zero, an odd value, a value near overflow and a negative odd value wherever the input permits it. For a binary search, also check that the update still shrinks the [search interval](../algorithms/search-boundaries.md#partition-two-sorted-arrays). Treat the change as a coding convention unless a benchmark establishes a speed difference.

## Start with the existing implementation

Check the project's utilities, data structures, and local naming before adding code. Verify whether indexes are inclusive, a rank is one-based, an update adds or assigns, a query mutates state, and a buffer can be shared. Respect the current interface and error behavior.

```text
for each request in its original order:
    load boundaries and parameters once
    if the shared summary decides this case:
        write the answer to its final position
        continue
    evaluate the remaining case with reusable scratch
```

**DO** factor invariants out of the loop. Size outputs from an already known count. If the count needs another full pass, compare that pass with expected growth and copy costs. Avoid materializing intermediates when the next stage can consume a value immediately.

**DO** use an array for homogeneous states indexed by a proved formula. Bound negative offsets and intermediate products. Preserve signed division and rounding semantics. Use equivalent shifts as described above. Measure any claimed performance gain from a change of expression. Name limits derived from the representation.

**DON'T** expand byte-packed visited flags into a larger layout on the assumption it will be faster. First check repeated clearing, incomplete final words, when entries become marked, and whether a generation counter can remove a pass.

## Pay for specialization only where needed

A custom primitive heap can avoid boxed priorities, object headers, or comparator dispatch. A stack can eliminate general queue machinery when order is strictly nested. Prove capacity, growth, tie handling, empty behavior, and overflow. Compare with a tuned existing implementation before retaining the custom one.

When a copy is required, prefer the runtime's bulk operation such as `System.arraycopy` in Java. First check whether computing directly into the destination removes the copy. In-place writes require ownership and a write cursor that never destroys unread input. For shared code include concurrent callers.

**Cost and verification.** Removing one allocation per iteration removes up to `n` allocated objects, even if peak live memory stays constant. Compare total bytes, allocations per result, full-path time, and adverse distributions. Keep the general implementation when the change adds overhead or shifts the cost to a more frequent path.
