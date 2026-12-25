# Choose dense, sparse, or shared storage

Use this when representation costs depend on key density, requested values, or data already available to the consumer.

## Compare bytes before choosing the format

Suppose producer and consumer share a base representation. For `m` distinct exceptions described by two 32-bit indices, the payload costs `8m` bytes. A bit per possible exception costs `ceil(D/8)` bytes for a domain of size `D`. At `D = 4096`, the mask costs 512 bytes and ties 64 pairs. Include tags, alignment, temporary storage, and decode time.

A membership mask discards order and multiplicity. If either matters, store that information separately or keep the original representation. Specify one format for ties, and encode a discriminator whenever lengths can overlap.

## Restrict the universe

If queries are known, map only the keys that can both occur and affect an answer to dense ranks. Intermediate dependencies may still be required even when nobody queries them directly.

```text
wanted = requested keys intersect possible result keys
for each input word:
    missing = wanted[word] AND NOT accumulated[word]
    if missing is nonzero:
        accumulated[word] |= incoming[word] AND missing
```

For a union-only calculation, skip saturated words. Stop when every required bit is present. Mask unused bits in the last word. A deletion or new query invalidates the saturation argument.

## Reconstruct from shared structure

If a consumer has a parent tree, endpoint pairs can encode extra ancestor paths. Ascending to reconstruct each path costs the sum of their lengths. Edge-disjoint paths cost at most `n − 1` total steps. Overlapping chains can take quadratic time. Preserve explicit continuations when parent pointers alone are ambiguous.

**Verify** round trips for empty, dense, repeated, and boundary-sized inputs, including 63, 64, and 65 bits. Measure representation changes at peak coexistence, including both old and new buffers.
