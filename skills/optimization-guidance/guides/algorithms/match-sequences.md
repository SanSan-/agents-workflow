# Reuse work across sequence searches

Use this when a loop compares overlapping substrings, traverses a shared dictionary, or repeatedly scans the same text.

## Choose what to preprocess

| Repeated input | Representation | Cost and condition |
| --- | --- | --- |
| One pattern of length `m` | Prefix function and a running matched length | Construction `O(m)`, scan `O(n)`. Each fallback shortens a previously extended match. Store `O(m)` prefix lengths. |
| Many keys sharing prefixes | Trie | One transition per symbol. Dense children cost `O(nodes × alphabet)` slots. Sparse maps cost entries and lookup overhead. |
| Many substring queries on a fixed text | Suffix automaton | Linear states and build time for a fixed alphabet with constant-time transitions. A query follows its symbols once. Count the actual transition representation. |
| Many segment equality checks | Prefix fingerprints with exact confirmation | Linear setup. Candidate checks can be constant time. Exact comparisons of equal or colliding blocks can still be linear. |

## Preserve the dictionary contract

```text
insert(key):
    increment pass count at root
    for symbol in key:
        follow or create the child
        increment pass count there
    increment terminal frequency
```

For a removal, first confirm the exact key exists. Decrement one occurrence along its path. A lookup must leave the tree unchanged. A terminal frequency already distinguishes words from prefixes. Use project conventions for names and absent transitions.

Keep exact lookup and prefix lookup as separate operations when required by the local interface. They may share a read-only path traversal. After inserting “ab” twice, “a” has exact frequency zero and prefix count two. Removing one “ab” reduces the prefix count to one.

In a suffix automaton, distinguish a suffix link from a character transition. Copy a clone's transitions independently if mutable. Give the clone zero original end occurrences. Propagate counts in descending maximum length so each longer state contributes before its link target.

**Fallback.** A single query may need only one scan. For the lexicographically greatest suffix, two candidates that match for `k` symbols permit eliminating a whole run after a mismatch. Prove the skipped suffixes lose to the corresponding shifted competitors, including overlaps, before skipping them.

**Verify** empty keys where supported, a word that prefixes another, duplicate removal, repeated characters, and the actual unit of comparison such as code points versus encoded units.
