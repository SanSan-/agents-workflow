# Test whether a layer earns its cost

Use this when deciding whether to add or remove an abstraction. Draw the current caller, interface and implementation. Write down what the caller already knows about ordering, validation, cleanup, recovery, data shape and access. Count independently maintained callers and genuine implementations.

## Try deleting the layer on paper

1. Inline one call conceptually, including failure paths. Which obligations disappear, and which migrate to each caller?
2. Check behavior outside the method body. An annotation, interceptor, configuration binding or public constructor can establish transactions, authorization, compatibility or ownership.
3. Compare the smallest alternatives. A local function, a concrete type, a callback and a module interface impose different migration and testing costs.

A wrapper that only forwards identical parameters to one implementation is a removal candidate if nobody depends on its identity. A single file reader that checks format version, bounds a read, and closes the handle on failure has a real responsibility even with one caller. A stable public façade may also keep an entire third-party schema private.

## Ask for the change that pays for the abstraction

KISS favors a small surface with few caller obligations. YAGNI defers speculative extension points. When a proposed factory only anticipates a hypothetical second vendor, describe how to introduce it later. If an existing vendor type already leaks into public signatures, the compatibility cost is present today. See [provider translation](../patterns/adapt-providers.md).

**Counterexample.** Removing a forwarding method on a managed service can turn a proxied transaction into an unprotected self-call. Test rollback on failure from the actual public entry point. A unit test calling an unproxied implementation cannot settle that question.

**Verify** callers, registrations, externally compiled users where relevant, trace or audit effects and failure cleanup. Compare exposed obligations before and after. Keep the simplest option preserving the observed contract. A count of layers alone cannot establish a defect or a speedup.
