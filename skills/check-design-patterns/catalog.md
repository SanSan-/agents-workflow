# Design review catalog

Search for one responsibility or failure at a time. Translate the request into a short English query. Use the file stem as the guide ID. Read the full linked article before using it.

## Boundaries

| Guide | Decision | Search terms |
|---|---|---|
| [Assign responsibility for one decision](guides/boundaries/separate-ownership.md) | Find the owner of a decision, its writers and its independent reasons to change. | share business rules, ownership, split responsibilities, cohesion, coupling, duplication, DRY, SRP, one writer, modules, independent teams |
| [Test whether a layer earns its cost](guides/boundaries/trim-abstractions.md) | Evaluate wrappers and indirection by what callers would have to do without them. | remove abstraction, unnecessary layer, middle man, pass through, simplify design, facade, deletion test, KISS, YAGNI, overengineering, anti patterns |
| [Define interfaces from client guarantees](guides/boundaries/define-interfaces.md) | Check substitutability and compatibility for each client capability. | public API, backwards compatibility, replace implementation, interface segregation, version contract, LSP, ISP, OCP, new client, weaker guarantees, consistency |
| [Check dependency direction with a witness](guides/boundaries/check-dependencies.md) | Distinguish static reachability, direct imports, cycles and runtime calls. | dependency direction, indirect import, cycles, package dependencies, dependency inversion, reverse dependency, layers, reachable, DIP, architecture graph, module boundaries |

## Patterns

| Guide | Decision | Search terms |
|---|---|---|
| [Choose a policy only where behavior varies](guides/patterns/choose-policies.md) | Separate a selectable algorithm from a fixed workflow or a command. | strategy, extend policy, choose algorithm, tariff, template method, command, switch, closed set, rules by customer, pattern selection |
| [Make legal transitions explicit](guides/patterns/model-transitions.md) | Model state, history, invalid commands, concurrency and repeated events. | state machine, state pattern, workflow transition, stale commands, version, reservation, cancellation race, concurrent events, finite automaton |
| [Translate a provider at the boundary](guides/patterns/adapt-providers.md) | Translate provider data, meanings and failures at an owned boundary. | adapter, provider integration, translate errors, gateway, facade, external SDK, vendor API, incompatible status, anti corruption layer |
| [Construct and release resources by lifetime](guides/patterns/construct-resources.md) | Place construction, lifetime, rollback and shutdown with a clear owner. | factory method, abstract factory, builder, construction, dependency injection, singleton, resource lifecycle, scope, shared client, close, partial initialization, ownership |
| [Order wrappers by the unit of work](guides/patterns/compose-wrappers.md) | Order authorization, caching, retries, metrics and audit by observable effects. | decorator, proxy, interceptor, middleware, chain of responsibility, wrapper order, retry metrics, access cache, audit per request |

## Systems

| Guide | Decision | Search terms |
|---|---|---|
| [Choose delivery semantics for each subscriber](guides/systems/publish-events.md) | Select delivery, ordering and lag policies independently for each subscriber. | observer, publish subscribe, listeners, subscriber lag, backpressure, event ordering, notifications, slow consumer, message delivery, coalescing |
| [Assign cleanup to the owner of the last use](guides/systems/settle-work.md) | Transfer exclusive responsibility for an asynchronous job and release exactly once. | concurrency, dispatcher worker, cancellation, shutdown, rejection, executor, memory reservation, inline execution, resource release, worker ownership |
| [Resolve uncertain effects before retrying](guides/systems/retry-effects.md) | Decide whether replay is safe and who can claim the next attempt across workers and restarts. | retry timeout, idempotency, uncertain outcome, duplicate operation, lost acknowledgement, external side effect, reconciliation, retry owner, lost reply, concurrent redelivery, competing claims, restart, lease expiry, stale worker, idempotency window, retry budget |
| [Preserve effects across independent commits](guides/systems/deliver-changes.md) | Close the commit-to-publish gap and make downstream effects safe on replay. | transactional outbox, saga, broker, database commit, atomic delivery, inbox, compensating action, event publication, distributed transaction |
| [Put reads where the complete request is known](guides/systems/place-reads.md) | Keep query ownership, consistency and end-to-end call counts explicit. | view database, query ownership, serializer, lazy load, N+1, batch reads, tenant, report, repository, cache invalidation, data access |

## Review

| Guide | Decision | Search terms |
|---|---|---|
| [Change an implementation in reversible steps](guides/review/migrate-safely.md) | Replace an implementation in stages without duplicating side effects. | refactor migration, branch by abstraction, compatibility, legacy clients, safe rollout, rollback, switchover, shadow mode, in flight requests |
| [Audit a defined scope against its actual rules](guides/review/audit-scope.md) | Audit files, packages or changes against real rules and state what remains unverified. | architecture review, inspect package, per file audit, project standards, review change, OpenSpec, missing specification, requirements, compliance, scope |
| [Keep a refactoring plan accurate across reviews](guides/review/track-findings.md) | Preserve evidence and identity across recurring reviews, fixes and partial rescans. | refactoring plan, repeated audit, reopen, deduplicate findings, closure, new violation, issue history, line shift, follow up |
| [Enforce a boundary in the build](guides/review/enforce-boundaries.md) | Turn an agreed boundary into a falsifiable build check and control legacy exceptions. | architecture test, ArchUnit, Spring Modulith, jdeps, Import Linter, dependency cruiser, CI, build rule, freeze baseline, forbidden imports, regression guard |
