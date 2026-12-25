# Translate a provider at the boundary

Start from the decision a caller must make. Define outcomes in the consumer's language with units, identity, missing values, freshness and retry safety. Then map each provider's documented responses to these outcomes. A shared transport code may carry incompatible meanings.

| Provider evidence | Consumer observation | Safe handling |
|---|---|---|
| A confirms an unknown reference | Missing | Return a domain absence if authorized |
| B uses the same transport code for an inaccessible account | Access unavailable | Preserve the access failure and investigate configuration |
| B returns success with a missing marker | Missing | Decode the body before treating the lookup as successful |
| Timeout or an unrecognized payload | Uncertain or incompatible | Keep the distinction needed by the caller. Never cache as a confirmed absence |

An **Adapter** converts one contract to another. A **Facade** can hide a multi-step protocol such as acquiring a token, paging and closing a cursor. Use both only if both responsibilities exist. If a required distinction cannot be recovered from the upstream response, narrow the promise explicitly or keep that provider out of this operation.

## Choose the smallest adapter

In the recommendation compare a pure translation function with an adapter that owns the call. The function can implement the entire adaptation if the integration already owns transport, parsing and error handling. If callers must select a protocol, catch vendor exceptions or inspect a provider response, move those steps behind the consumer operation. For instance, translate minutes to seconds in a function. Hide a paged remote lookup and its cursor behind a single lookup operation. The number of providers alone does not decide the shape.

Keep provider types and exceptions in the integration module. Select the provider where configuration is owned. Preserve diagnostic correlations without exposing credentials. Set one owner for retry and deadline policies. An inaccessible account does not imply that a retry is safe.

**Verify** a shared contract suite using recorded, sanitized fixtures or controlled doubles for each provider. Include the same status with different meanings, embedded failures, empty results, unknown fields and a timeout. Assert domain results and caller actions. Check that adding a provider leaves unrelated consumers unchanged. See [resource construction](construct-resources.md) and [retry safety](../systems/retry-effects.md).
