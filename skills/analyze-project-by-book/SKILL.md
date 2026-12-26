---
name: analyze-project-by-book
description: Compare applicable practices from literature or existing notes with project requirements, implementation and evidence. Use before recommending or making project decisions based on a source. Separate proposals from accepted requirements. Write only within the requested scope and follow the existing project documentation process.
---

# Compare a source with a project

When using this skill directly, check `~/.agents-workflow/preferences.md` if present. Apply only the rules for the current task and project.

Use this step when a book, article, study, manual or set of notes informs a project assessment or decision, even if the source was found during the task. For a standalone summary finish with [make-book-notes](../make-book-notes/SKILL.md). Skip isolated factual lookups.

## Start with the source findings

If starting directly here, first read and apply [make-book-notes](../make-book-notes/SKILL.md) in full. Reuse findings already prepared in the current task. Use available notes as the starting point and check their edition and scope. A separate saved summary is unnecessary for a comparison.

For each material practice retain the source location, edition, claim, preconditions, example, exceptions, checked quantities and limits on verification. Resolve differences in definitions, units, versions and operating conditions before comparing outcomes. Treat an unverified retelling as a limited source. A recommendation can support a proposal without creating an obligation.

## Identify the project evidence

1. Read the project entry point. Identify the user scenario, environment, accepted requirement and current owner. Distinguish approved decisions from proposals and legacy references.
2. When OpenSpec governs the project, follow its entry point, governance and applicable appendices. Check the project's product and architecture context, relevant capability specifications and active changes under the [documentation rules](../../instructions/project-documentation.md#openspec-по-ходу-работы). Trace any migrated product requirements document to the current owner.
3. Otherwise use the project's existing specifications, decisions, manuals or issue process. If a contract is unknown, say so and limit the comparison to observed facts. Do not introduce a documentation system to perform a comparison.
4. Trace the relevant behavior from its actual entry point to the observable result. Inspect applicable settings, code, data, tests and available evidence. Check which environment, variant and paths they cover. A setting, a written test and a verified run support different claims. Search hits locate candidates. A failed search does not establish absence.

## Decide applicability before coverage

Classify each material practice at the narrowest supported scope. State the reason and the evidence. Use the user's format and write the assessment and project documents in Russian.

| Assessment | When to use it | What follows |
|---|---|---|
| Неприменимо | A necessary condition is demonstrably false or the proposal conflicts with an accepted constraint in this scenario. | Show the condition and a counterexample. Exclude it from the work plan. |
| Не проверено | Applicability or the actual behavior cannot be established from the available evidence. | Name the missing evidence, its owner if known and the check that would resolve it. |
| Есть | Evidence covers the applicable behavior at the stated level. | Cite the working path or evidence. Keep it out of the improvement plan. |
| Частично | A supported part and a concrete unmet part are both demonstrated. | Separate them and propose only the confirmed missing part. An unexamined part stays unverified. |
| Отсутствует | The relevant path is fully accounted for and rules out the practice, or a decisive observation proves the required behavior missing in that case. | Show the scope of the negative evidence and how to check a remedy. |

For example, a disabled control and a recorded bypass at the only entry point establish a gap there. Missing records from another service leave that service unverified. If a guide permits a delay that the project forbids, the delayed approach is inapplicable.

## Check each conclusion

For each claim, including every result in a table or example, identify the fact or applicable rule that establishes it. Check the current project and a proposed alternative separately. When illustrating the effects of a rejected recommendation, label them as hypothetical. Include only consequences its assumptions determine.

If the same facts and rules allow different outcomes, keep the part they share. Omit unrequested detail. For a requested value that remains undecided, state what is known and which rule or evidence is missing. Where the rules determine a unique result, give it and explain how it follows.

For example, two teams share first place and another team scored fewer points. Both 1, 1, 2 and 1, 1, 3 satisfy a rule about the winners alone. The lower score establishes that the team did not win. If the rules define a team's place as one plus the number of teams ahead of it, two teams ahead give it third place.

## Deliver only the authorized result

- **Comparison or review.** Link the source section and its conditions to the project rule, observed evidence, conclusion and a discriminating check. Use concrete inputs and expected outcomes, including a boundary or failure case where material. Distinguish proposed checks from completed ones. For a chat-only or read-only task, provide the result in the answer without file changes.
- **Proposal or plan.** Record only justified gaps in the authorized document or existing queue. Respect its format. State the impact, proposed action and acceptance check. Include priority, status, task and definition of done in a requested work plan. Keep proposals separate from adopted requirements. Preserve existing entries and avoid duplicating completed work.
- **Implementation.** Follow the project's decision and documentation process before coding. Preserve user constraints and apply the relevant design and performance guidance. Verify the changed path and neighboring scenarios. Report actual outcomes and unresolved gaps without treating an unrun check as a pass.

For an authorized OpenSpec proposal, use the relevant active change and its existing proposal, design, tasks and requirement deltas as applicable. Keep the accepted specification in force until adoption. For a new capability use the local schema for goals, users, boundaries, requirements, storage, risks and acceptance scenarios. Add contextual diagrams where warranted. Update the project's change log only when the project process and scope call for it. Do not create parallel PRD or PLAN files. In other projects, keep their existing owners and lifecycle.

Before finishing, [check each conclusion](#check-each-conclusion) in the final text and verify the changed file set. For edits, inspect links, preservation of existing behavior and applicable validation results. Separate pre-existing failures from changes caused by the work. Respect the requested scope, use UTF-8 without BOM for new text and preserve existing encoding.
