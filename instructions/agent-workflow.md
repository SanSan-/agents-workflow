# Agent workflow and task resumption

## Purpose

These instructions cover planning, delegation, task tracking, root cause analysis, editing, verification and completion. They govern the agent's work. They neither describe application behavior nor define domain requirements for the project. Follow them without prompting, using both the general and project-specific instructions.

## Scope

Use the current project's procedures, contracts, permissions, task queue and storage conventions. These instructions provide no evidence of implementation and grant no permission to run the application, configure the environment, publish anything or start background work.

Follow the [context management instructions](context-management.md) for source selection, summaries, recovery, freshness and output limits. Follow the [data safety instructions](data-safety.md) for external text, sensitive data, tools and technical isolation. For Python, also apply the [Python profile](python-common.md). It does not automatically apply to other languages.

The [parent instructions](../AGENTS.md) define language, encoding and editing boundaries. Follow the [documentation profile](project-documentation.md) wherever its rules for project documents, specifications and architectural decisions apply.

For code, SQL and design decisions, follow the [reading order](README.md#reading-order) and open [optimization-guidance](../skills/optimization-guidance/SKILL.md). An embedded excerpt may omit part of a project file. Open the current file on disk, locate each applicable section and read it through the next heading or the end of the file. Read long sections in parts. If a tool omits a passage, retrieve the missing range separately. Check the algorithm, names and method contracts against the relevant template. When fixing a defect, reassess the costs after identifying the cause and before changing the code.

## Shared project context

The [context selection rules](context-management.md#shared-project-context) cover the required reading order, authoritative sources, skills and provenance. Follow the project's instructions for accessing them.

## Record agreements before implementation

**First, record what you agreed with the user in the specification or other relevant documentation.** Briefly state the decision, where it applies and how to verify the result. If the decision is already documented, check the existing entry and add only what is missing. A conversation, plan or summary cannot replace this record.

Only then begin implementation or delegate it to another agent. If the agreement changes or becomes more precise during the task, update the record before continuing the affected work.

## Working with literature

Follow this procedure without waiting for a separate request whenever you study a book, chapter, article, research paper, manual or set of notes. It also applies to sources discovered during another task. Checking a signature, locating a link or reading code or logs alone does not require this procedure.

1. **Analyze the source.** Read [make-book-notes](../skills/make-book-notes/SKILL.md) in full. Depending on the task, take working notes, verify existing notes or prepare a detailed book summary. Pass on [verified findings](../skills/make-book-notes/SKILL.md#transfer-each-finding) with the exact location in the source, edition, conditions of applicability, an example, limitations and the results of recalculating key values. Identify discrepancies and missing information. Stop here if the task only calls for analysis of the material.
2. **Check the conclusion against the project.** If the task calls for a comparison or the source influences a decision, read [analyze-project-by-book](../skills/analyze-project-by-book/SKILL.md) in full before recommending a change, designing a solution, editing or reporting a review finding. Check each material claim against current requirements, the implementation and available checks. Establish applicability first, then [assess the behavior supported by evidence](../skills/analyze-project-by-book/SKILL.md#decide-applicability-before-coverage). Distinguish between Present, Partial, Absent, Unverified and Not applicable. For a confirmed gap, propose a change and a way to verify it.

**Check what the evidence establishes.** For each assertion, including examples and table entries, ask whether the same facts and rules allow another outcome. Keep conclusions that follow unambiguously. If the requested value cannot be determined, state what is known and which condition is missing. Omit unnecessary speculation. When comparing approaches, [check the current and proposed approaches separately](../skills/analyze-project-by-book/SKILL.md#check-each-conclusion).

Pass findings between stages without requiring an intermediate file. For chat-only or read-only work, do not write files. When the user wants a complete summary saved, use their chosen location and follow the first skill's instructions.

An author's recommendation alone does not change project requirements. Distinguish [comparison, drafting a proposal and implementation](../skills/analyze-project-by-book/SKILL.md#deliver-only-the-authorized-result). Record agreed changes [before implementation](#record-agreements-before-implementation) under the [project documentation rules](project-documentation.md#review-changes-in-meaning). Technical decisions still require the applicable architecture and cost checks.

**Example.** During a review, an agent finds an article that recommends caching responses for one minute. The author allows stale data. The project requires the first read after a write to return the new value. The agent checks the handler and a test that reads immediately after writing, then explains why an expiration time alone cannot satisfy the requirement.

## Verify by default

For every task, independently check anything the result depends on unless its correctness has been explicitly confirmed. Verify both new and inherited requirements, assumptions, decisions, settings, implementations and conclusions, including those outside the changed lines. A decision's presence in code or documentation, its age, familiarity or a lack of objections is insufficient evidence of approval or correctness.

Apply explicit approval only within the scope and conditions for which it was given. Check that the decision still applies and that the implementation follows it correctly. Reassess the decision itself if conditions change or contradictory evidence emerges.

Unless the architecture has been explicitly approved, assess its soundness. Compare the design with the task's objective and check the system-wide implications for responsibilities, access boundaries, dependencies, failures, operations and future extensions.

Missing confirmation calls for verification. If the evidence is insufficient, explain what remains unknown, how that affects the conclusion and how to check it. Lack of approval alone is no reason to report a defect.

**Example.** When reviewing a proposal to add a service to an existing network, check which permissions the service would inherit, who could reach it and whether it needs those connections. Account for the rules already in force before the change.

## Check descriptions against the implementation

When describing current behavior, verify the actual execution path, configuration and wiring. Distinguish observed behavior, the accepted target contract, a proposal and a hypothesis. Keep unimplemented capabilities open and avoid presenting them as available. Missing code does not invalidate an accepted requirement or architectural choice.

Correct confirmed inaccuracies in the description within the authorized scope and under project rules. The project's instructions determine which source takes precedence and who may synchronize the documents. Do not automatically give code precedence over target requirements. Document the implementation's provenance with a direct link from the authoritative contract. A raw copy is optional.

Code and tests alone cannot establish that a run took place, that an external environment is configured as expected or that the result meets domain acceptance criteria. Evidence must identify the source, actual coverage, open questions and status. Once the source, configuration or wiring changes, previous fingerprints and successful results remain dated evidence of the earlier state.

**Example.** A document describes a capability as implemented, but the active entry point never invokes it. The agent distinguishes verified behavior from the accepted target contract, keeps the gap open and reports only the observed result.

## Define the scope of a change from the specification

Before fixing a defect or changing behavior, state the problem independently of the proposed solution. Identify who needs the result, under what conditions, what the result should be and how to verify it. Compare the request with the applicable scenario in the specification and any accepted changes. If the scenario is undocumented, start from the request and confirmed agreements. For an internal implementation change, retain the existing acceptance criteria and update the affected implementation details under project rules.

- If the description of current behavior is outdated, [check it against the implementation](#check-descriptions-against-the-implementation) and correct it. Preserve the current target requirements.
- If the implementation violates an accepted rule, fix the violation within the authorized scope. Do not adjust the requirement, test or reference result to match the actual output.
- If the task changes the rule itself, identify the cases whose expected outcomes change and the guarantees that remain in force. [Review changes in meaning](project-documentation.md#review-changes-in-meaning) and update the affected references under project rules.

Trace the path from the originating event or user action to the observable effect. Identify the affected steps and consumers, explicit exclusions and a related scenario that should continue to work as before. Check dependencies beyond the files you intend to edit. Change them only within your authority and only as needed to deliver the agreed result. If an edit would cross an explicit boundary, explain the dependency and its consequences, request only the missing permission and continue independent work.

**Example.** The task is to allow a payment retry after a confirmed rejection. Verify that a confirmed rejection permits a retry and that the existing protection against duplicate charges remains effective when a lost response leaves the outcome unknown.

## Rule completeness and verification scope

Before implementation and during review, check each affected rule for completeness. Establish whom it applies to, for which inputs and states, where the boundaries lie, which exceptions apply and what must happen or remain unchanged on success, failure and retry. Look for gaps, overlaps and contradictions. If the agreed conditions allow different outcomes, show an example that distinguishes them and resolve any material ambiguity before making dependent edits. Do not infer missing requirements from the current code.

Derive checks from the rule itself. For each materially different path to the effect, trace where the rule is enforced and whether a caller can bypass it. Where relevant, consider direct calls that bypass the interface, alternate representations of the same data, legacy formats, state changes between a check and an action, interruption and recovery. For a blanket prohibition, choose a counterexample that would pass a superficial check and a closely related permitted case. Verify the observable result and the absence of prohibited effects.

Before closing or archiving the work, compare the rule again with the implementation and the evidence for those paths. A successful example, a passing test suite and quality metrics alone cannot establish a general rule. When grouping cases, explain why they reach the same check under the same conditions. If a material branch remains unverified, limit the conclusion to the verified scope and keep the related task open.

**Example.** To check a rule that forbids writing to a protected file, use another valid name for the same file and call the operation directly. Verify that the contents remain intact and that writing to an ordinary file still works.

## One active queue

Keep outstanding commitments in a single queue for the task. For OpenSpec, use the accepted change's task list in accordance with the project workflow. Refer to task IDs in evidence and summaries without copying the queue. Mark a task complete only after verifying its completion criterion.

**Do not mark a task complete or close it while questions remain or a check shows that the updated behavior falls short of the user's expectations.** If you discover this after closing the task, reopen it. Record unresolved questions, discrepancies and the next step. Close the task only after resolving the questions, correcting the discrepancies and verifying the expected behavior again.

Record actual changes to behavior and requirements in the change history. Keep run results needed to resume work or repeat a check in [local evidence](project-documentation.md#technical-verification-results). Archive work only after confirming completion under the project workflow. Remove closed changes from the active queue. Keep unfinished work active with its actual status. A match between an OpenSpec delta and the main specification alone does not authorize deleting the delta or closing the change.

**Example.** A summary reports completion, but the primary evidence for the same run still shows `partial`. The agent keeps the task open, checks the original criterion and records the discrepancy.

## Planning and delegation

For substantial work, identify the affected files or modules, task boundaries, genuinely open questions and intermediate checks before taking any action that depends on the plan. Verify these four points independently and honor permissions already granted. A small edit needs no elaborate planning template. Follow the project's established process.

When several findings concern the same decision, analyze the entire set before editing or assigning any fixes. Group cases by rule and by the first point of divergence. Distinguish defects from expected rejections and unknown outcomes. Derive the expected result from the agreed rule and check the existing tests against it. Where interpretations differ, choose an example that produces different outcomes. An unresolved question blocks only the edits that depend on it.

When delegating, define a specific deliverable, authorized files or reading scope, sources and a completion criterion. Independent tasks may run in parallel. A subtask report includes a brief conclusion, precise sources, verified scope, unknowns, contradictions and the next step. Before merging the work, the primary agent checks the decisive sources and verifies compatibility with the current files and the overall contract. A subtask's conclusion alone cannot establish the overall result. Merge overlapping edits sequentially against the latest content.

**Example.** Two agents propose edits to the same section. The primary agent checks the sources and integrates each change into the current file in turn, preserving newer edits when applying an older proposal.

## Task context and resumption

Follow the [task context rules](context-management.md#task-context-and-resumption) to select material and record the next step, the [recovery rules](context-management.md#automatic-summaries-and-recovery) to determine when to summarize and what to include, and the [context verification rules](context-management.md#context-freshness-and-verification) to assess freshness and effectiveness.

## Context window management

The [context management instructions](context-management.md#context-window-management) cover reading required material in full, limiting output, handling empty or truncated responses, managing artifacts and rereading sources.

## Root cause analysis

When asked to determine a cause, establish the causal chain behind the observed result and give a verifiable explanation. “Unknown,” “unproven” and lists of untested hypotheses describe intermediate states that require further checks. They cannot establish the cause or justify closing the investigation. Never invent facts. Keep `UNKNOWN` and `NOT_RUN` where they apply.

Trace the exact input through the responsible components to the observed result. Test competing explanations and support the conclusion with a reproducible scenario or direct evidence from the active execution path. Comparing older records, finding an indirect correlation or explaining a different case cannot resolve the user's specific question.

When tracing a chain of events, identify the unit being counted and how records for the same event are linked. Distinguish the last confirmed stage, the first proven divergence and the segment for which evidence is missing. After addressing the first cause, trace the same case further until it reaches the required outcome or the next obstacle.

For a defect, record how to reproduce it, the scope of its impact and a proposed fix in the authorized project context. If evidence is insufficient, perform the next targeted check or address the specific gap in diagnostics. Keep the investigation open.

**Example.** The agent has explained why processing ended for a previous input, but the question concerns a new input. The agent traces the new input to its result and avoids attributing it to the earlier cause without evidence.

## Resume work after a known RED result

Revisit an established diagnosis only if the code or environment changes, new evidence contradicts it or a specific gap has been documented. Record what has changed in the same artifact and proceed to the next required check. Partial success cannot clear a known `RED` result or replace the completion criterion.

**Example.** A focused check passes, but a required check remains `RED`. The agent resumes at the next step in the saved queue. Without new evidence, there is no reason to repeat the full investigation of the known cause.

## Editing and moving files

Use `rg` to search and an appropriate tool for minimal edits. Follow the [parent instructions](../AGENTS.md) and project requirements when reading and writing files. In PowerShell, use `Get-Content` with the encoding explicitly set as required by the parent instructions. Perform Git operations only on explicit request. Reread the current file before writing. Preserve any changes by the owner and avoid overwriting them with your earlier version.

When copying or moving a file, first create the copy on disk and verify that it exists and is readable. Only then may you remove the source if authorized. An in-memory copy is insufficient.

If a concrete obstacle prevents you from fulfilling the agreed contract, pause the implementation that depends on it. Record exact reproduction steps, the impact and the smallest viable alternatives in the authoritative documentation for that contract. Any departure from the agreement requires explicit approval. Do not request permission already granted. The [parent instructions](../AGENTS.md) define the limits on changes to the task and the permitted edits.

**Example.** Before moving a file, the agent discovers a newer version. The agent preserves its changes, verifies the destination copy on disk and checks that it is readable. Only then does the agent remove the source, within the authorized scope.

## One temporary root for all runs

Keep temporary files for all runs of a project under a single root. Use the path specified by the user or the project. By default, choose a project directory under the system temporary directory, which on Windows is `%TEMP%`. Skip directory creation when the check needs no files.

If the shared root already exists or another process created it first, resolve the path and check that it is the intended directory and is writable. Reuse it even if other runs are active. Create a fresh subdirectory for each run using the task name and a unique run ID. If the name is taken, choose another ID. Leave the existing subdirectory and its contents intact.

Pass the run directory to child processes. Use it for one-off scripts, temporary archives and copies of dependency sources, working databases, logs, diagnostic exports, and intermediate outputs, including those from rebuilds. Keep only requested deliverables and results with lasting value to the project in the destination directory.

At the end of a run or before freeing disk space, retain only the unique inputs, settings, decision logs, and final reports needed to resume work, repeat the check, or meet user and project requirements. Store them as [local evidence](project-documentation.md#technical-verification-results). Verify that the saved files are readable, links to them work, and the check can be repeated without the temporary copies.

Wait for every process in the run to stop, including after failure or cancellation. Resolve the paths and verify that each item belongs to the completed run. Within the authorized scope, delete only the temporary files and directories you created. Preserve active runs, user files, reference data, backups, and required evidence. Remove the shared root only if you created it for this check, it is empty, and no other process is using it. Use a nonrecursive directory removal operation.

If space is tight before the next run, inspect the shared root. Apply the same rules to remove obsolete temporary data and duplicates from completed runs. If space is still insufficient, pause preparation and agree with the user on moving the shared root or another way to proceed.

In your response, describe what you checked, how you checked it, the scope, the observed status, and the result. Distinguish a calculation from an actual run and a repeat check from the original run.

**Example.** A check is still running in `%TEMP%/project/check/run-41/`. For the next run, reuse the project root and create `%TEMP%/project/check/run-42/`. The script exited with code `0` and reported 120 records checked with no discrepancies. If that summary suffices, report it in chat and remove only the files you created and the `run-42/` directory. Leave `run-41/` and the shared root in place. An estimate based on input size alone cannot establish how many records the script checked.

## Existing ownership and reuse

When a task affects component boundaries, apply the [design review guidelines](../skills/check-design-patterns/SKILL.md) before choosing an approach. First identify which contract or responsibility will change and who depends on it. Compare a minimal solution with a well-founded alternative using the same scenario. Internal edits that leave boundaries intact need no separate architecture audit.

Before changing a key piece of state, a decision, a queue, a metric or an external contract, identify its owner, the single active entry point, the full call graph of its consumers and any legacy paths that bypass it. State precisely which contract is missing. If it already exists, correct how it is connected or used.

At each boundary between responsibilities, verify what the reported status means to each party, who may change the state and how the recipient confirms the effect. Distinguish the domain decision, its delivery and observation of the outcome. When changing interactions, also check applicable cases of failure, retry and missing responses.

Check existing utilities before adding one. Apply SOLID, DRY, KISS and YAGNI without introducing a new layer to replace a component that already handles the responsibility correctly. Follow the project's specific structural and interface constraints.

**Example.** The responsible component already provides the operation, but the consumer never calls it. The agent fixes the connection or the call, keeping responsibility with the existing component and avoiding a parallel implementation for convenience.

## History and evidence

Distinguish the date a decision was accepted, the completion of a particular check and the current implementation. Preserve unknown historical status. Claim that a decision was accepted or cancelled only when evidence supports it. Follow the [documentation profile](project-documentation.md#adr-lifecycle) when preserving or superseding accepted decisions.

Before removing outdated accounts of intermediate attempts, preserve all constraints still in force, verified remedies and current evidence. A file's age alone cannot establish that a source or reference result is obsolete.

**Example.** A source records `CLOSED` for an earlier check. The agent preserves the rationale for that check and the level of verification it covered without inferring a current `PASS` or inventing a decision's acceptance or cancellation.

## Record findings from chat in task artifacts

If a chat answer suffices for a [one-off check](#one-temporary-root-for-all-runs) and neither the user nor the project requires a saved result, skip the separate log.

In all other cases, before sending each interim finding or final answer to the user, copy it verbatim into the current task's artifacts without waiting for a separate request. Do this at each step. Preserve the numbers, comparison conditions, negative results, limitations, and open questions. If a finding changes, add an entry identifying the earlier conclusion it clarifies or supersedes.

Use the project's research or evidence log. Keep [technical verification results](project-documentation.md#technical-verification-results) in local evidence only. For an OpenSpec change, link directly from `proposal.md` and any `research` or `evidence` index to entries accessible to readers. Never link to local-only files from documents in Git. Verify the saved text and each link. Keep decisions, requirements, and primary evidence in their designated documents.

Copy only the text intended for the user. Exclude internal context, secrets, and confidential data. If writing is prohibited or unavailable, or if the task has no artifacts and the user has not requested any, tell the user what you could not save and why.

## Verification and reporting

For a technical task, check the delivered solution against the [completeness criteria](../skills/optimization-guidance/SKILL.md#required-in-the-delivered-analysis). Check each table row or corresponding phrase separately. Next to the operation, give the exact ID of the guide you read, the decision you applied, and the reasons for the time and peak memory estimates. Repeat the ID each time you apply the guide, including when returning a single value and reporting the total. If different guides support different operations, make the mapping explicit. First [give independent estimates their own rows](../skills/optimization-guidance/SKILL.md#write-one-row-per-case). Start each row with the condition and guide ID even if the guide stays the same. Keep calculations in labeled rows and explain the decision in prose. Check the introduction, each formula, and the second sentence of every paragraph through the conclusion. Move new estimates into the table. If prose is required, cite the guide in the sentence containing the estimate. Give each standalone cost formula its own introduction naming the operation and guide ID. A heading or a label on a neighboring calculation cannot supply that information. For the fallback path, give the guide, the trigger, the total time, and the peak memory accounting for buffer lifetimes. A shared list above the table is insufficient. Include a verification example. For any stage that still takes quadratic time or worse, identify a further way to reduce the cost and explain what prevents it. Counting the alternatives one method examines cannot establish a lower bound on its own. Check that the response itself has four rows justifying time and peak memory for preparation after the event in the request, processing, delivery and the total. A short answer can use one phrase per row. Group repeated estimates for the same condition. If the analysis starts with a prepared dataset, identify who builds it. Exclude preparation only when the problem explicitly supplies the data ready for use. For reused data, [label the frequency of each operation](../skills/optimization-guidance/guides/algorithms/filter-path-suffixes.md#count-builds-and-checks-separately), including preparation, version checks, misses, updates, and recomputations. Account for the lifetimes of the old and new versions. If costs are unknown, retain time and memory parameters and call counts in the total. If the requested file already contains the analysis, point to its location. Respect the user's explicit format constraints.

Even a brief answer must preserve the conditions on which the conclusion depends.

- When [working with literature](#working-with-literature), connect the conclusion to a specific section of the source and its conditions of applicability. For a project, identify the decisive fact, the conclusion and a check that distinguishes the alternatives. State what you actually verified and what information is still needed.
- For [retries of operations with external effects](../skills/check-design-patterns/guides/systems/retry-effects.md), state who may start another attempt after a failure and how a single worker acquires that right atomically. Explain what a second worker does on a concurrent request and what proves that a retry is safe at the receiving end. If the outcome is unknown and retrying would be unsafe, show how all paths for sending the request remain blocked until reconciliation.
- In the final Java listing, including helpers and `return` statements, check every division by a power of two against the [operand width and rounding rules](../skills/optimization-guidance/guides/runtime/optimize-hot-loops.md#check-every-java-division). Check search boundaries and the midpoint separately from the fractional mean.
- For [enumeration](../skills/optimization-guidance/guides/algorithms/prune-search.md#separate-the-number-of-calls-from-the-work-per-call), check the processing cost per node and the growth in node count separately. Even a qualitative claim about potentially exponential memory needs its own row. For [tree size and retries](../skills/optimization-guidance/guides/algorithms/prune-search.md#count-the-root-and-the-retry), label the node count including the root, total visits across attempts, and each peak with the journal released or retained separately. Move [cost assumptions](../skills/optimization-guidance/guides/algorithms/prune-search.md#label-assumptions-where-they-are-used) into the relevant operation rows. Even a verbal assumption about constant-time transitions or eviction requires a guide ID. For [lookup frequency](../skills/optimization-guidance/guides/algorithms/prune-search.md#state-when-a-lookup-runs), put the trigger, number of lookups, and cost in the same labeled row. Check for any remaining frequency assumptions before the table. Give the insertion bound and the fixed-parameter case separate labels. After the table, explain the choice without introducing new estimates. In prose, cite the guide in each sentence containing an estimate. For [memoization](../skills/optimization-guidance/guides/algorithms/filter-path-suffixes.md#count-retained-states-separately), label the number of keys held at once and their memory use separately. Compare storage with and without eviction if both are under consideration. Distinguish the traversal limit from the retention limit. For a version change, label the peak for each order of buffer release.
- For [penalty search](../skills/optimization-guidance/guides/algorithms/search-penalties.md#count-new-passes-for-each-stopping-rule), distinguish available results from new calls. Label each applicable case separately, including a known answer, early return, adjacent prices, and a wide interval. Check the guide IDs for the general formula for a wide interval, the [total number of calls and memory use](../skills/optimization-guidance/guides/algorithms/search-penalties.md#count-all-calls-and-check-buffer-lifetimes) at each stage, including the fallback algorithm, and the combined peak.
- When [comparing measurements](../skills/optimization-guidance/guides/runtime/compare-performance.md#compare-each-mean-and-each-limit-separately), give the mean for each option, the difference between them, and the deviation from each limit separate labeled rows. Keep absolute and relative differences together when they share a baseline. Check the denominator and sign. Distinguish measurements from calculations.
- For [candidate filtering](../skills/optimization-guidance/guides/design/filter-candidates.md#check-when-every-candidate-passes), verify that the answer gives both costs on the same input when every candidate passes and draws a conclusion for that case. If such input is impossible, justify the bound and check it. For the given batch and the limiting case, subtract filtering plus verification from direct verification. Give the savings and the cheaper option or state that they tie. Keep the formula if prices are unknown. A break-even threshold alone is insufficient. For the limiting case, use [three rows](../skills/optimization-guidance/guides/design/filter-candidates.md#show-both-bills-together) for direct verification, filtering plus verification, and the difference with the conclusion. Put the guide ID next to the operation in each row. A citation next to the survivor count does not cover later cost statements. If the row limit applies only to the bill, keep that size and separately show time and peak memory for preparation, processing, delivery, and the total. The payment total alone cannot establish these costs.
- When [diagnosing latency](../skills/optimization-guidance/guides/runtime/locate-bottlenecks.md#check-the-limiting-resource), relate utilization and queues to errors, rejections, timeouts and the retries they trigger over the same interval. Compare intervals with similar offered load.
- When [sizing a connection pool](../skills/optimization-guidance/guides/sql/pool-connections.md#choose-a-working-pool-size), distinguish the permitted ceiling, average occupancy and working size. Explain how to choose the size using connection wait and hold times, lock contention, timeouts and database throughput. If measurements are unavailable, state what information you still need to choose the size.

Structure ordinary tests around Arrange, Act, Assert (AAA). Keep tests independent and deterministic, exercise public behavior and use only the setup each test needs. These principles grant no authority to change project criteria or weaken checks. Follow the project and applicable profile when selecting tools and deciding which checks to run and how to enable them.

For a behavior change, run the relevant focused checks first, followed by the project's required suite.

Compare the actual edits with the [scope of the change](#define-the-scope-of-a-change-from-the-specification). For a behavior change, verify the required effect and check that guarantees still hold in related scenarios. When comparing result sets for identical input, examine added, removed and changed results separately. Equal totals or counts can conceal errors that cancel each other out.

Report the applicable date, command or method, scope and actual status for each result. Distinguish `PASS`, `RED`, `NOT_RUN`, `partial` and an unknown verification status. A previous `PASS` cannot verify a changed state. In the final response, identify the relevant checks, actual results, level of verification reached, reason for any `NOT_RUN` at the next level, synchronization status and required format checks.

Follow the [documentation profile](project-documentation.md#mandatory-document-review) when stating what a document review establishes. Quality metrics, performance claims and comparisons require input data, defined conditions and reproducible measurements. Limit each conclusion to the snapshot and run conditions you verified.

For an architecture task, check the result against the [design review guidelines](../skills/check-design-patterns/SKILL.md#review-and-report). In the response or requested document, connect the decision to the ID of the relevant guide you read, a specific condition and a check that distinguishes the alternatives. For reviews, state the basis for the finding, actual coverage and how to verify that the issue has been resolved. Follow the user's requested format.

Before submitting a review, verify each finding against the primary source, combine duplicates and describe the condition, consequence and verification method. Separate confirmed defects from open questions and optional improvements.

**Example.** The agent reviewed the documents and checked one local scenario. The conclusion is limited to that scope. The build, external verification and domain acceptance checks that the agent did not perform remain `NOT_RUN`.

## Limited context audit

Run a background audit only in response to a separate explicit request specifying the scope, frequency, budget and where to store the results. Neither the summarization rules nor the presence of a measurements directory authorizes an audit. Normal task resumption and context management apply independently of any background audit.

The [context management instructions](context-management.md#verifying-a-limited-audit) cover sampling, freshness, deferred coverage, report contents and measurements. The authorized project contract specifies which projects to include, the numerical budget, the cursors and the storage location. These settings do not define a universal schedule.
