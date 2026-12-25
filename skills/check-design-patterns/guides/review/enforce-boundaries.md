# Enforce a boundary in the build

Start with the exact unit, source set, prohibited target, direction and exceptions. Decide whether to forbid direct references, transitive paths, cycles or runtime interactions. Include generated or test code only where the rule applies. Fail or flag an unexpectedly empty import set. A missing module must not yield a reassuring green check.

## Select evidence the build already supports

- Java. Use [jdeps](https://docs.oracle.com/en/java/javase/26/docs/specs/man/jdeps.html) for compiled edges, then [ArchUnit](https://www.archunit.org/userguide/html/000_Index.html) for recurring package and cycle rules. In a [Spring Modulith](https://docs.spring.io/spring-modulith/reference/verification.html) application check allowed dependencies and published interfaces, accounting for deliberately open modules.
- Python. Configure [Import Linter](https://import-linter.readthedocs.io/en/stable/contract_types/forbidden/) with the intended treatment of indirect imports.
- JavaScript and TypeScript. Use [dependency-cruiser](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md) with the project's resolution aliases and a reachability rule where required.
- For dynamic dispatch, reflection, permissions and runtime I/O, exercise the real composition with a focused integration test. A static check has a different scope.

Use existing tooling first. A design review does not authorize new dependencies or a change to build policy.

## Ratchet an approved legacy set

Identify a violation by rule, source symbol and disallowed target, with additional stable detail if sites differ. Exclude line drift. Compare the current set `C` to the reviewed exceptions `B`. Fail on `C − B`, even when the total count falls. After a complete successful scan retire fixed exceptions from `B − C` through the project's approval path. A partial scan cannot retire exceptions. Never regenerate the accepted set from unreviewed results in CI. Assign an owner and expiry.

**Verify the check itself.** Introduce a known forbidden edge and require failure. Allow an approved public dependency. Check an intermediate module if the rule is transitive. Shift lines, fix one exception, shrink the approved set, then reintroduce it and require failure. Test a stale baseline, empty scan and two distinct violations that exchange places. See [dependency witnesses](../boundaries/check-dependencies.md).
