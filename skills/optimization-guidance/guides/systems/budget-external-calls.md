# Count database and remote calls per complete operation

Use this for repeated reads in event handlers, imports, simulations, exports, and tests. A batched loader can still feed several callers that each perform one external read per record.

## Count at the boundary

Trace a representative input through dispatch, listeners, mapping, serialization, completion and cleanup. Give each call a purpose. Count logical requests, executed statements, protocol round trips, attempts, rows and bytes separately. A profiler sample identifies where time may go. It cannot count executions. Use a counting adapter for a deterministic test and correlate with [database counters](../sql/rank-query-costs.md) for the actual run.

| Purpose | Safe reduction to investigate |
| --- | --- |
| Immutable input shared by several listeners | Load once per compatible version and pass the required fields |
| Partially cached history | Read validated missing spans, including interior gaps |
| Current mutable owner or permission | Recheck at the required boundary under the authoritative protocol |
| Command with side effects | Preserve transaction, ordering, deduplication and uncertain-outcome handling |
| Logging or serialization | Pass recorded facts, check for lazy reads after the main operation |

A local replay may have a single authoritative owner for read-only dispatch. Validate the exact identity and generation on delivery. A replacement owner invalidates the old route immediately. A time-to-live cannot establish ownership. Production paths and failure simulations still need every required consistency check. Never replace authorization or a transaction with a convenient local view.

## Derive an assertion

Partition misses by scope, version, endpoint and any required flush boundary. In each group `g` let `m_g` count compatible distinct misses and `B_g` be the number that fit one request. Assume full batches except the last, one call per batch, no retries, and one page per batch. Let `C` count enumerated fixed calls and `A` count mandatory calls whose number can vary.

```text
calls = C + sum_g ceil(m_g / B_g) + A
```

For two groups with 5 and 3 misses, capacity 4, one setup call and two mandatory checks, expect `1 + 2 + 1 + 2 = 6`. Pooling all eight keys predicts five and can mix scopes. A hidden lookup on each of eight deliveries raises six to fourteen. Add another consumer to test whether reads are actually shared. Count the calls **after** all results are consumed.

Variable payloads, deadline flushes, paging or partial batches change the formula. Sum the actual pages per flush and account for individual retries. Charge [all attempts](limit-remote-work.md), including the initial call. Bound bytes and in-flight calls as well as keys. A larger pool cannot reduce the number of requests.

## Price grouping and reconstruction

For `n` input requests, `m` distinct in-scope keys and `r` returned rows, expected hash grouping and reconstruction cost `O(n + r)` with fixed-size keys. Retaining the order, index and rows costs `O(n + m + r)` slots plus payload. Streaming bounded partitions can reduce retention but may duplicate reads at boundaries. Add transfer, service, queueing, decoding and ordered delivery. Parallel calls overlap in elapsed time and retain simultaneous buffers. Compare [set reads](../sql/batch-reads.md) and [bounded writes](../sql/batch-writes.md) under the same semantics.

**Verify** [the counting adapter](../../tests/test_delivery.py) on empty, exact, partial and scoped batches, duplicate keys, missing rows, a late listener, owner replacement and a retry. Compare ordered outputs and command counts with a direct reference. A passing mock does not measure a real query plan.
