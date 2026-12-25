# Assign responsibility for one decision

Use this when several entry points validate a rule, mutate the same state or disagree on a result. Start with a concrete decision such as “may this order be refunded today?” Trace the event through callers, background jobs, imports and repair tools to the authoritative write.

## Find what must change together

List the owner that can authorize a change, the inputs and version used, the place that decides, and each consumer that can bypass it. Single responsibility (SRP) groups behavior that changes for one reason. DRY gives a single definition to a piece of knowledge. Two copies of the same expression may encode different knowledge.

| Question | Consequence |
|---|---|
| Must a policy correction reach all channels on the same date? | Share the decision and its effective version. Migrate every bypass. |
| Does only one channel authenticate a particular credential? | Keep that check at its trust boundary. Every route must still meet its own access contract. |
| Can retention and eligibility change independently? | Keep two named policies even if both use 30 days today. |

**Example.** Two importers resolve a customer by email. One must reject ambiguous matches, the other may send them to review. Share normalization and lookup when tenant, identity and version semantics match. Return ambiguity explicitly. Keep disposition with each consumer. Avoid one global “handleCustomer” with mode flags.

## Decide how far to move the boundary

Assess how much private knowledge crosses it, how far a change travels and how frequently that detail changes. Use actual callers and a known change. A stable value used inside one package rarely justifies a new service. A rule shared across independently deployed clients may need versioned data or a single decision point. Include latency and consistency on failure in that choice.

When a shared cutoff changes, give a concrete boundary case in the recommendation. State the unit and whether equality qualifies. For example, if access expands from 7 to 10 full days inclusive, day 7 qualifies under both versions, day 8 changes from denied to allowed, day 10 qualifies only under the new rule and day 11 still fails. Run the same inputs through every channel on both sides of activation. Label assumed values and check an independent rule stays fixed.

**Verify** how stale callers, duplicate commands and failed writes affect the decision. First repair a bypass of an existing owner. Add a component only for a missing responsibility.
