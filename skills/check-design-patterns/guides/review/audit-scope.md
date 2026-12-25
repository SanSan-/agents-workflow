# Audit a defined scope against its actual rules

Use the requested file, package, module, change or project as the coverage unit. Resolve package names using source roots, build definitions and project search. For a complete audit enumerate the relevant files first, inspect each and record exclusions. For a change review identify introduced and existing issues separately. Follow dependencies beyond edited lines when the conclusion needs them. Never silently present a sample as the full set.

## Establish the applicable contract

Follow the active project route and the user's additional rules, including a supplied Markdown rule list. Keep normative requirements, accepted design decisions, observed code and preferences distinct. A missing local rule cannot turn a stylistic preference into a violation. A demonstrated behavioral defect can still be reported with its reproducer.

**OpenSpec projects.** Follow the actual owner of each requirement. Use the project's entry point to find its normative appendices and applicable architecture, engineering, testing and quality rules. Trace applicable capability specifications and active design and tasks. Respect projects that give this route exclusive authority. Other repositories can use different sources.

Compare scenarios, guards, exceptions, links and observable outcomes. For a modification compare the complete old and proposed rule. Verify a rename by meaning. For a removal identify prior behavior and check that it is gone where required. Missing baseline or implementation evidence leaves that specific result unverified.

## Report coverage and consequences

For each file name the location, applicable rule, witness, consequence and smallest corrective step or bounded clean result. Link several files to one underlying finding. For partial access, give the checked numerator, known denominator and unknown files when available. Cite the exact import, caller or trace. Do not copy entire files or expose secrets.

**Verify** a violating file, a legal exception and an inaccessible file. Give a chat-only assessment when requested. Never fabricate an active change or force a plan into an unrelated directory. For follow-up see [finding history](track-findings.md).
