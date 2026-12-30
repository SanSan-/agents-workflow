# Project documentation and specifications

## Purpose and scope

These instructions cover how to write and maintain project documents, specifications, architecture decisions, and supporting evidence. Read them in full before working on documentation, requirements, acceptance criteria, or architecture decisions. In an OpenSpec project, read them before starting any project work, including code changes, root cause analysis, and verification. Keep confirmed causes, fixes, and findings about the project up to date as you work.

The [main instructions](../AGENTS.md) cover language, writing quality, encoding, and the scope of edits. The [agent workflow](agent-workflow.md) covers planning, the task queue, root cause analysis, and general checks. See [context management](context-management.md) for source selection and summaries, and [data safety](data-safety.md) for safety rules. Follow the project's own procedures, storage locations, commands, and criteria. Projects that do not use OpenSpec need not adopt it.

## What belongs in a specification

Describe the project itself. Cover its purpose, users, observable behavior, interfaces, constraints, division of responsibilities, accepted architecture decisions, and acceptance criteria. Keep development and operational rules that impose specific constraints on this project.

General guidance on writing requirements, using the Easy Approach to Requirements Syntax (EARS) or finite-state machines (FSMs), organizing documents, and working with agents belongs in shared instructions, skills, or specialist references. Naming the project or giving one project-specific example does not turn general guidance into a project requirement. A notation can express a requirement without making the notation itself mandatory.

An architecture decision record (ADR) justifies a significant architectural choice for the project. A documentation convention or general workflow alone does not warrant an ADR. Preserve existing contracts and security constraints when removing unrelated guidance.

## Product changes and lifecycle

For each product change, describe the user need, scenario, constraints, and observable acceptance criterion as part of the product development lifecycle (PDLC). Link the requirement to the design decision, implementation, verification, and release information throughout the software development lifecycle (SDLC). Keep the process proportionate to the task. A documentation edit alone does not constitute an application release.

**Example.** A document clarifies an existing contract. Check its links to the decision and supporting evidence. Do not create a release entry for the edit.

## Requirements and concrete examples

Use Specification by Example to describe the goal, responsible actor or system, relevant starting conditions, triggering event if any, and observable outcome. Choose concise examples that distinguish success, relevant boundaries, exceptions, and competing interpretations.

State numbers, units, ordering, settings, identities, and timing whenever they affect the result. Do not hide a significant condition in a test helper or default value. Give the actual value or cite its precise, versioned source. Incidental technical fields can remain in setup code. A shorter explanation must still cover every required input, case, check, and level of acceptance.

If a boundary case is ambiguous, consult the current contract and the code that handles it through the project's authorized channels. If a product decision is missing, record the open question. Avoid inventing an expected result and continue any independent work within scope.

Use the EARS patterns below to express the contract. In OpenSpec, keep the `### Requirement:` heading, a normative `SHALL` or `MUST`, a separate `#### Scenario:` heading, and `WHEN/THEN` steps with `GIVEN` where needed. Separate independent rules and keep related consequences of one event together. Decide [what belongs in a specification](#what-belongs-in-a-specification) independently of the notation.

| Rule | Example wording |
|---|---|
| Ubiquitous | The system SHALL provide the result. |
| State-driven | WHILE the condition holds, the system SHALL provide the result. |
| Event-driven | WHEN the event occurs, the system SHALL perform the action. |
| Optional feature | WHERE the feature is enabled, the system SHALL provide the result. |
| Unwanted behavior | IF an error occurs, THEN the system SHALL respond as specified. |
| Combined state and event | WHILE the condition holds, WHEN the event occurs, the system SHALL perform the action. |

State both conditions explicitly when a rule combines a state and an event. A continuing state differs from a one-time event. When an optional feature is enabled, its requirements still apply in full. One rule may have several related outcomes.

**Example.** The result depends on a time unit and an enabled setting. Name both conditions in the example, even if a test helper supplies default values.

## Review changes in meaning

When a requirement changes materially, check whether its scope expands or narrows and how the change affects observable behavior, related requirements, examples, checks, and architecture decisions. Record necessary updates and unresolved links in the existing authorized task or evidence record. Cosmetic edits leave behavior unchanged. No separate register or new comparison tool is required.

Reread the text without relying on the conversation. Check that readers can understand the conditions, outcome, and terminology. Keep independent concerns separate even if combining them would reduce the file count. Keep each rule cohesive so readers can follow it without piecing together unrelated fragments. Within scope, update affected definitions, examples, and references together. Reuse the existing vocabulary, capability, and stable IDs. In OpenSpec, organize completed capabilities by system function, keep tasks in the change, and explain consequential choices in ADRs. A book or guide can support an accepted rule without becoming required reading in its entirety.

Before using a recommendation from the literature to justify a requirement change, [check how it applies to the project](agent-workflow.md#working-with-literature). For a comparison, give the conclusion, supporting evidence, and a way to verify it. Before turning an example's outcome into a requirement or acceptance criterion, [check the basis for each expected value](../skills/analyze-project-by-book/SKILL.md#check-each-conclusion). If asked to prepare a proposal, record the confirmed gap in an existing project document or task queue. In OpenSpec, use the relevant active change and avoid parallel `PRD` and `PLAN` documents. Keep the current requirements in force until the proposal is accepted. Elsewhere, follow the project's approval process and document structure.

Before editing an OpenSpec requirement, compare it with related open changes, applicable architecture decisions, and the current version in `openspec/specs`, if present. For each `ADDED` requirement, check for duplication and conflicts with existing rules.

Before synchronizing a `MODIFIED` requirement, compare the full text of the current and proposed versions. Even when scenario titles match, compare conditions, exceptions, expected outcomes, and mandatory references. Trace each behavioral change to the request or an accepted decision. Within the scope of the task, restore any guarantee omitted by mistake. Verify references where they appear in both the open change and the main specification. If two versions conflict and there is no basis for choosing between them, leave the issue open in the related task. A file's edit date alone does not determine precedence.

## Traceability and state machine verification

For each behavior change, maintain a trace from the requirement to the evidence.

`Requirement or scenario → existing owner and actual entry point → test, test selector, or other verification method → evidence and status`

Reuse existing IDs and artifacts. Keep [one active queue](agent-workflow.md#one-active-queue). If a check is missing, identify the gap and the next step. Do not claim a pass.

Describe the observable rule in the agreed domain language. Keep setup and automation calls distinct from the operation under test. On rejection, verify that prohibited effects did not occur, even when the error code is correct. Checking one data transfer object (DTO) alone cannot establish that the entire execution path works. For a finite-state machine, show the initial state, event, guard conditions, transition or rejection, observable effect, and any additional effect that must not occur. Cover retries, stale events, and changes of ownership where applicable.

In project documentation, link the requirement to its actual entry point, scenario, and verification method. Keep the full trace with observed results only in [local evidence](#technical-verification-results). The following table is a suitable format for that local record.

| Requirement or scenario | Owner and entry point | Check or selector | Result and scope |
|---|---|---|---|
| Stable ID or precise link | Actual file or method | Existing test or document review method | Evidence link, date, status (PASS, RED, NOT_RUN, or partial), and layer actually verified |

**Example.** An event fails a transition guard. Verify that the system rejects the event, stays in the original state, and produces no prohibited side effect. Check repeated delivery separately if it applies.

## Architecture decisions

Make significant architectural choices before implementation. These include component boundaries and responsibilities, interactions, data ownership, the execution model, and major system constraints. Record the status, context, decision, meaningful alternatives, consequences, and conditions for reconsideration in the ADR. A choice remains a proposal until accepted.

A general workflow, documentation method, parameter, method name, dependency version, command sequence, individual fix, or check result does not warrant a separate ADR on its own. Keep these details in the documents responsible for them. Exclude links to code, implementation files, classes, methods, internal paths, configurations, scripts, tests, line numbers, commits, execution records, and implementation snippets from ADRs. Do not use existing code to justify the choice. References to requirements and other architecture decisions are appropriate. Keep links to implementation and verification in specifications, examples, or evidence. Never invent a date for a past decision. Follow the [ADR lifecycle](#adr-lifecycle) for accepted, replacement, and cancelled decisions.

**Example.** A decision defines where one component's responsibility ends and another's begins. The ADR explains the choice, alternatives, and consequences. The example mapping identifies the implementation file and verification method. Local evidence records the result. If the date of the original decision is unknown, leave it unknown.

## ADR lifecycle

In OpenSpec and other project documentation, preserve accepted decisions when the architectural choice changes. Do not rewrite or delete the original ADR. Record a replacement in a new ADR before implementation. The original decision remains in force until its replacement or cancellation is accepted. Then retain the original record with the single status `cancelled`.

For a replacement, link the old and new ADRs to each other. For cancellation without replacement, state the reason without creating a fictitious successor. Editorial changes to an unaccepted draft require neither a new ADR nor a cancellation history. Do not create an edit history for the initial specification.

## Explanatory and instructional writing

- **Use clear terminology.** Prefer familiar, precise wording in prose, headings, diagram captions, table cells, auxiliary values, marker descriptions, and names for error patterns. Give a standard technical name in parentheses on first use when it helps readers recognize the concept. Examples include a `dummy node` or `sentinel node` at the boundary of a linked list, a `sentinel value` or `marker` as a placeholder, and a `level marker` to separate levels in breadth-first search (BFS). Use natural headings that describe the specific mistake instead of labels such as `Wrong <technical term>`.
- **Introduce domain terms early.** Use established terms when they make an idea easier to recognize. For example, when explaining disjoint set union (DSU), first show how pairs of linked elements form connected components. Shorten the name to `components` only once the meaning is clear.
- **Reread the draft.** Assume the reader is unfamiliar with the directory, domain, and local abbreviations. Identify each abbreviation, named technique, and unfamiliar term at its first appearance. Explain it before relying on it. Repeat until readers can follow every step of the reasoning.
- **Explain ideas where they arise.** Fill in missing assumptions, unexplained techniques, and gaps in reasoning in the relevant section. Avoid leaving these explanations until the end. Connect topics through the problem, a simple approach that fails, the invariant, an example, the limits of applicability, and the conclusion.
- **Keep the tone natural.** Avoid mechanical or bureaucratic prose. Rewrite a sentence that reads like an inserted label as a natural transition or observation. Let the reasoning show the connection instead of announcing that `this establishes continuity between X and Y`.
- **Address the reader directly.** Explain the subject without narrating the writing assignment. Avoid phrases such as `this section should`, `this article describes`, `we will look at this below`, `explain this here`, `as requested`, or `this is outside the main topic of the current folder`. The material should stand on its own as a finished article.

## Portable documentation

Keep personal paths, individual checkouts, and developer environments out of universal project prerequisites in OpenSpec, README, RUNBOOK, ADRs, and other shared documents. Use relative links and clearly defined parameters. Preserve actual target paths, standard installation locations, and explicitly scoped local examples when a procedure or contract needs them.

## History and dates

Before the first release, describe the current baseline specification. Avoid invented releases, versions, and dated accounts of draft revisions. Keep session dates and rejected ideas out of the release history. Preserve verified history for released projects, significant incident and verification dates, source dates, and required time fields.

## Initial specification and numbering

Before the project first launches, review all structural numbering in the initial specification after every update, deletion, merge, or rename. Check every requirement family, section, subsection, list at each nesting level, task, decision register, and numbered document. Each independent sequence must be consecutive from the project's intended starting value. The first remaining number does not set a new starting point.

After a deletion or merge, close gaps without empty entries or obsolete aliases. Update IDs, filenames, labels, links, anchors, and both ends of abbreviated ranges together, including incoming references. Preserve requirement meaning, scenarios, unfinished work, and accepted architecture decisions. Keep version numbers, ports, protocol identifiers, and numbers from external procedures unchanged. After launch, preserve stable IDs and authentic historical references.

## Working with OpenSpec

Record confirmed causes of failures, fixes, and findings about the project as soon as you establish them, without waiting for a reminder. Keep requirements, architecture decisions, domain examples, remedies, and task items consistent across the current specification and the change. Follow the [ADR lifecycle](#adr-lifecycle) when recording an accepted decision.

Store run logs and summaries separately under [technical verification results](#technical-verification-results). Keep these records and links to their local files out of shared documentation. Update the project documents as work proceeds. A chat message or a final report cannot replace those updates. Explicitly leave unresolved causes and unverified work open.

## Synchronization and completion

For a material change in behavior or contract, or a verified fix, update the affected requirements, architectural context, examples, evidence, and active task in accordance with project rules. Follow the guidance on [substantive records](#substantive-records) and the [ADR lifecycle](#adr-lifecycle). Keep the circumstances of the agent's work out of the project history.

Place each diagram next to the requirement or process it illustrates. Give it a descriptive title beginning with “Diagram of …” and name the subject explicitly. Avoid a separate collection of diagrams detached from their context. Use the project's locations and format for the changelog.

**Example.** Previously verified behavior changes. Update the associated contract and evidence in the same work cycle. Routine editing does not create a release or an architecture decision.

## Substantive records

When updating OpenSpec, capture requirements, decisions, confirmed causes of failures, and findings that matter to the project. Avoid entries that merely recap a conversation, describe moving edits between directories, document a cleanup, or announce that a check ran. Preserve current constraints, open questions, and significant evidence. A document check cannot establish that a build or deployment succeeded or that the system works.

## Technical verification results

Follow the [temporary storage and cleanup rules](agent-workflow.md#one-temporary-root-for-all-runs) for logs and summaries of test, lint, build, SonarQube, and document validation runs. If you need to retain these materials, use the project's local evidence files excluded from Git. Keep them out of shared project documentation and its archives. This applies to README, CHANGELOG, context and example files, specifications, ADRs, proposals, designs, and task lists. This restriction also covers short summaries of run dates and durations, passed and skipped counts, measured coverage, analysis IDs and statuses, hashes of the checked snapshot, and PASS/FAIL/NOT_RUN logs. Create a technical report for publication only at the user's explicit request.

Preserve domain requirements, reproduction steps, acceptance criteria, regression scenarios and expected results, significant defect causes and fixes, open gaps, and task completion markers. A coverage threshold is a criterion. The coverage measured in a particular run is a technical result. Cleaning up documentation does not waive required checks or authorize closing unverified work.

Documents in Git must not reference ignored or local-only evidence files and reports, even as plain text paths. Check tracking status and ignore rules. A file present on one machine may be unavailable to repository readers. Remove inaccessible references without adding procedural disclaimers. Leave ignore rules intact and never force-add a file just to support a link. Local evidence may reference requirements, tasks, and tests in Git.

During cleanup, preserve unique, significant results in local evidence without making new claims about checks performed. Give the user a brief summary in the response. Avoid creating a separate project documentation entry for that summary.

## Mandatory document review

Before completing changes to shared project documents, apply [project-docs-check](../skills/project-docs-check/SKILL.md). Verify the actual working copy, final changes, portability, and clarity for a reader without the chat history. Correct confirmed violations within the authorized scope and flag anything unverified. If the skill is unavailable, perform these checks manually and report the limitation.

A successful document validation does not establish a successful build or deployment, the security of an external environment, or acceptance against domain criteria.
