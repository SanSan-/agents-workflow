# Update many Boolean states in a single word

Use this when a transition applies the same shift or Boolean operation to a dense set of states. A packed membership flag by itself saves space. A whole-word transition can also save work.

## Translate a set update into a shift

For nonnegative 0/1 subset sum up to target `T`, bit `s` says whether a sum of `s` exists. Initially only bit zero is set. Adding weight `w` sends every old sum `s` to `s + w`. Keep the old set too, giving `next = old OR (old shifted left by w)`.

For weights 3 and 5, the reachable sets are `{0}`, `{0,3}`, then `{0,3,5,8}`. With one item of weight 3, sum 6 must stay absent.

```java
static boolean canReach(int[] weights, int target) {
    if (target < 0) throw new IllegalArgumentException();
    long[] bits = new long[(target >>> 6) + 1];
    bits[0] = 1L;
    for (int weight : weights) {
        if (weight < 0) throw new IllegalArgumentException();
        if (weight == 0 || weight > target) continue;
        addWeight(bits, weight);
    }
    return (bits[target >>> 6] & (1L << (target & 63))) != 0;
}

private static void addWeight(long[] bits, int weight) {
    int words = weight >>> 6, shift = weight & 63;
    for (int dst = bits.length - 1; dst >= words; --dst) {
        int src = dst - words;
        long moved = bits[src] << shift;
        if (shift != 0 && src > 0) moved |= bits[src - 1] >>> (64 - shift);
        bits[dst] |= moved;
    }
}
```

A destination word reads its source word and, for a partial shift, high bits carried from the preceding word. Descending writes preserve those sources. A forward pass can reuse the same item across words. With weight 64 and target 128, it could incorrectly set bit 128.

**DO** handle shifts divisible by 64 explicitly. [Java shift semantics](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.19) make a long shift by 64 act like a shift by zero. Unused top bits cannot move downward here. Mask them before counting states or performing right shifts.

## Price the width

The array has `L = floor(T/64) + 1` words, taking `8L` payload bytes. Each item touches at most `L` words, for `O(L + nL)` word operations including initialization. For `T = 1,000,000`, that is 15,626 words and 125,008 payload bytes. At fixed word width this remains pseudopolynomial in the numeric target. A 64-bit word does not guarantee a 64-fold speedup.

**Fallback.** Sparse sums or a huge target favor a sparse frontier or [meet in the middle](prune-search.md). Boolean reachability discards counts, rewards, and parent choices. For those contracts keep the required metadata or use a different recurrence.

**Verify** against a descending scalar table at 0, 1, 63, 64, 65, 127 and 128, repeated items and empty input. See [USACO Guide on bitsets](https://usaco.guide/plat/bitsets?lang=cpp).
