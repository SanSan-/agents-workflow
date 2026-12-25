# Limit remote calls, retries, and duplicate requests

Use this when a remote operation dominates latency, fans out to several dependencies, or repeatedly fetches the same value.

## Remove calls before adding parallelism

Request only needed fields, combine compatible keys, and reuse a result within its valid scope. For independent operations, bound fan-out by available capacity, memory, and the remaining deadline. Propagate cancellation where shared work permits it.

```text
remaining = deadline - monotonic_now()
if remaining <= 0: finish with the agreed timeout result
attempt_budget = min(per_attempt_limit, remaining)
perform operation with that budget
```

Recompute the remaining time after queueing, acquiring a connection, each attempt, and each delay. Reserve time for cleanup and returning a result. Never let every layer reset the end-to-end clock.

## Make retries affordable

Retry transient failures only if replay is safe. For an uncertain outcome, [check replay safety and claim the attempt](../../../check-design-patterns/guides/systems/retry-effects.md) before sending again. A stable key alone does not ensure that the receiver will suppress duplicates. Bound attempts at one appropriate layer. With three attempts at each of three nested layers, one request can reach the deepest dependency 27 times. Add jitter to bounded backoff and honor server guidance. See [AWS on timeouts and retries](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/).

Make the policy explicit. If replay is unsafe, allow one attempt and reconcile an unknown outcome. For u distinct loads, f dependencies per load and at most a attempts per dependency, the upper bound is u × f × a calls when retries occur at that layer alone. A deadline may stop attempts earlier. Serial attempts add time. Overlapping attempts also retain more buffers. Cap the live requests separately from the call count.

## Choose the scope of reuse

Try request-local reuse before retaining cross-request data. For overlapping calls or shared cached results, [share a cache miss and reject stale fills](share-cache-loads.md). Include immutable keys, generation checks, invalidation and pending loads in the design.

**Fallback.** If reuse is low, a request-local map or direct fetch may be cheaper. Return stale data only under a contract allowing it. Test cold start, invalidation during a load, simultaneous misses, an unavailable dependency, and an operation committed before its acknowledgement was lost.
