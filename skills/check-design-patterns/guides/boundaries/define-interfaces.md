# Define interfaces from client guarantees

Use this when adding an implementation or changing a public contract. Start with a consumer that already works. Turn each promise into an observation after success, rejection, timeout and cancellation. Include ordering, freshness, error types, mutability, resource lifetime and side effects when observable.

## Check a replacement

For the same legal call sequence, a substitute must accept every previously valid input, preserve promised outcomes and invariants, and respect permitted effects. This is the behavioral test behind the Liskov substitution principle (LSP). Matching signatures only check part of it.

```text
client writes version 8 and gets a success receipt
client reads through the same handle
contract requires version >= 8
a replica that returns 7 fails this client
```

A read-only archive that throws on every write cannot serve an existing writer either. With interface segregation (ISP), a reader can depend on a narrow read capability. A narrow reader that promises fresh data still excludes a lagging replica. Offer a separate stale-read contract with an explicit bound, route the strict client to a current source or wait for a version under a defined deadline and failure contract.

## Evolve the public surface

List source, binary and wire consumers separately. An added required field, an unknown enum, a changed default and a new exception can each break old clients. Keep the old entry point during a staged migration. Adapt only where semantics can be retained. Explicitly name an incompatible operation or version when a weaker guarantee is intentional.

Open/closed design (OCP) makes a proven variation extendible without editing every stable caller. A closed list of units can stay a table. See [policy selection](../patterns/choose-policies.md) when algorithms vary.

**Verify** one contract suite against every promised implementation. Include old reader/new producer and new reader/old producer, a negative implementation, writes followed immediately by reads, and the documented failure mode. State exactly which clients remain incompatible.
