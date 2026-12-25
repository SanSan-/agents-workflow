# Construct and release resources by lifetime

Use this for factories, composition roots and long-lived clients. Name the creator, owner, borrowers, last permitted use and release action for every handle. A resource can be shared only when its concurrency and identity rules allow that scope.

| Resource | Typical owner | Exit condition |
|---|---|---|
| Concurrent transport without request identity | Application or service instance | Stop admission, finish or cancel and settle active borrowers, then close |
| Credentials and request headers | One job | Isolate between jobs and drop at completion |
| Response stream | Acquisition site until explicit transfer | Close on consumption, decode failure or abandoned handoff |

## Choose the smallest construction mechanism

Direct construction in a composition root suits a fixed dependency. A factory centralizes a genuine selection or repeated acquisition protocol. An Abstract Factory coordinates a compatible family such as a codec and its decoder. A Builder helps validate staged optional configuration before work starts. A single shared instance can be injected explicitly. Global mutable state creates hidden lifetime and test-order dependencies.

Register cleanup immediately after each successful acquisition. Before handoff the creator unwinds owned resources in reverse order on failure, preserving the original cause. After handoff the receiver releases exactly once. A borrowed transport survives request failure. A pooled connection normally returns to its pool when the borrower closes its handle. Follow the actual library contract.

**Counterexample.** A method returning a lazy stream from a scope that already closed the response breaks on first consumption. Keeping the scope open without a responsible caller leaks handles. Either consume inside the scope or expose an explicit closeable result.

**Verify** failure before and after the second acquisition, concurrent jobs with different identities, unconsumed output, close failure and shutdown with active borrowers. Count acquisitions, transfers and releases separately. Check actual peak handles with [pool-connections](../../../optimization-guidance/guides/sql/pool-connections.md) or [limit-remote-work](../../../optimization-guidance/guides/systems/limit-remote-work.md) when relevant.
