# Managing context and resuming tasks

## Purpose

These instructions cover source selection and reading, summaries, task recovery, freshness checks and limits on tool output. Apply them as you work without waiting for a separate request. They do not define application behavior.

## Scope

Use the current project to identify the entry point, mandatory rules, owners, storage locations and permissions. The [agent workflow](agent-workflow.md) covers planning, delegation, the work queue, root cause analysis and file operations. The [main instructions](../AGENTS.md) cover language, encoding and the scope of edits. The [documentation profile](project-documentation.md) governs specifications and the lifecycle of decisions. The [data safety instructions](data-safety.md) cover external data, tools and isolation.

## Shared project context

Start at the project's designated entry point and read all applicable mandatory rules in full. Then select sources based on the specific question, contract owner, component and current task. A quick reference, link or summary cannot replace reading a mandatory rule in full.

Each project contract needs one authoritative source that defines it in full. General methods belong in the relevant instructions or skill. Use precise links to that source in overviews and related documents. When condensing material, preserve unique conditions for behavior, security and compatibility, along with all constraints and exceptions. User materials, reports, code and verification results supply evidence. They do not create a parallel set of rules or a second work queue.

In projects that use OpenSpec, follow the established process for managing current requirements, tasks and architectural decisions. Do not impose one project's directory layout, required files, dates, versions, commands or numerical limits on other projects.

A skill or plugin describes how to work within the user's task and the project's rules. Keep complete procedures in SKILL.md and the skill's resources. Resolve a reference to a former document by finding the current authoritative source for that contract. Do not create a parallel specification or rewrite the skill without a separate task. If you cannot find the corresponding source, record the specific gap without inventing a requirement.

**Example.** A skill refers to an old product requirements document (PRD). The project's entry point identifies where those requirements now live. The agent uses the current contract without copying the PRD or editing the skill to redirect the reference.

## Source provenance

Keep a verifiable direct reference to the original source, the relevant date, a fingerprint of the snapshot you read and its verification status. Avoid requiring a complete intermediate copy when the original is accessible through an authorized route. Before removing intermediate copies, verify that the originals remain accessible and that you have preserved all necessary text unique to those copies. An earlier SHA-256 digest no longer identifies the contents of a changed file.

When studying literature, follow the [source review process](agent-workflow.md#working-with-literature). When reusing notes, keep each claim tied to a specific edition, section and the extent of the text available. Recheck affected conclusions when the edition changes. Distinguish the original text, a paraphrase and your own calculations. When shortening text, preserve the scope of the conclusion, its assumptions and any missing conditions the answer depends on. If sources disagree, compare their assumptions and flag unresolved contradictions.

Moving a document or archiving a piece of work leaves inherited obligations open. Retain the original IDs, statuses, known failure, dependencies between checks and next step. A historical result applies to its own snapshot and cannot establish current acceptance.

Read session history only within the authorized scope. Distinguish a direct instruction from the owner, an assistant's claim and actual evidence. Report the completeness of metadata, automated selection and manual review separately. Sessions and memory do not form a parallel source of rules. Compare any decision you find with later sources and the current contract. Then record the confirmed domain conclusion or open question and its scope in the appropriate project source. Store technical results and their provenance under the [local evidence rules](project-documentation.md#technical-verification-results). Never copy secrets or entire conversations.

**Example.** A historical document links to an accessible trace. The agent checks the original trace and the status of its snapshot. The reference alone warrants neither another raw copy nor a current PASS.

## Task context and resumption

Once you have followed the mandatory reading path, choose the remaining sections based on the current question, owner and task. If you know the exact source, use it directly instead of loading entire logs or past discussions. Search or read again when there is a gap, a change to the source or conflicting evidence.

For long tasks, automatically save and restore a checkpoint under the [summary rules](#automatic-summaries-and-recovery), including before handing off or pausing work. The checkpoint cannot replace the queue, accepted requirements or primary evidence. Preserve the reasons for rejecting alternatives and the status of unfinished work.

**Example.** The exact source is known and unchanged. The agent uses it and the saved summary to take the next specific step without loading the entire log.

## Automatic summaries and recovery

During a long task, save a short checkpoint summary without waiting for a separate request whenever any of these conditions applies.

- You receive a warning that context compaction is imminent or are about to initiate compaction yourself.
- You are about to pause, hand over the work or delegate a substantial subtask.
- You have finished a significant part of the work or are about to change phases.
- Large responses have accumulated and you are about to start another substantial batch of reads or commands.
- You see the first sign of losing a constraint, reopening a settled question, rereading a source without cause, restarting a broad investigation of a known cause or returning to a rejected solution.

If a reminder fails to restore a constraint, pause the dependent action until you recover the exact context. Continue independent authorized work. Check an up-to-date summary without creating a duplicate. No universal timer, exact percentage of the context window or separate summary agent is required. Do not invent unavailable metrics.

Update the task's existing checkpoint through the project's designated process. Store the summary in an authorized local artifact excluded from Git under the [rules for technical results](project-documentation.md#technical-verification-results). Keep it out of shared project documentation and OpenSpec change files. If there is no suitable location or the operating mode or owner prohibits writing, include the summary in a permitted response and mark it “not saved to disk.” Never bypass a write restriction. Do not create a fictitious change proposal, separate queue or verification log just to store a summary. The [documentation profile](project-documentation.md#substantive-records) covers substantive project records.

Include the following in the summary.

- The date and author of the update, the goal, scope and phase.
- Accepted decisions and reasons for rejecting significant alternatives.
- The owner's permissions and prohibitions, completed work and affected paths.
- Facts distinguished from hypotheses and how to verify them.
- For checks, the relevant date, selected set or selection criterion (`selector`), run ID, reference and actual status.
- For unfinished runs, the ID and path to the final evidence.
- The blocker and the exact next step.

Preserving every constraint takes priority over a fixed line count. Refer to queue items by ID. Omit the full history of attempts, logs, secrets and complete conversations. A summary cannot override a later direct instruction from the owner, a verified fact or an accepted target contract. When delegating preparation of a summary, the lead agent verifies the sources and saves the result.

After compaction or when resuming work, review the project's entry point, current task and saved summary. When working directly on specifications without a separate OpenSpec change, use the current requirements and authorized context for that task. An unrelated active change cannot replace those sources. Check the files and state needed for the next action before resuming dependent work.

If unexpected compaction leaves you without a record, or if the summary is stale, recover the context from the precise sources available. Keep unknowns, RED, NOT_RUN and partial results explicit. An old process ID (PID) or session ID does not prove the process is still running. Before repeating a costly run, check the previous execution using authorized operations. The absence of a final result neither authorizes a duplicate run nor implies PASS.

If you return to a rejected solution without new evidence, stop the dependent edit, recover the reason for rejection from the current context and update the same summary. After a file or setting changes, an earlier PASS remains dated evidence for its own snapshot. Mark the required check of the new state as NOT_RUN until it runs.

Writing a Markdown file alone cannot free space in the context window, install handlers, start a new chat or schedule background work.

**Example.** After unexpected compaction, the summary still records an unfinished process as partial. The agent checks that run and its final evidence. A missing outcome in the summary gives no grounds for another costly run or a PASS.

## Context freshness and verification

For each review, identify the source, person or agent responsible, actual coverage and status. The update date applies to that review alone. It cannot establish that all code or the external environment is current. If a source changes, evidence conflicts or resumption fails, recheck the affected rule and links directly. Mark anything unverified with an explicit status.

Correct confirmed context errors in the existing authorized task context. Record the problem, required source, exact correction and next step. Do not create an incident or an entry in the original specification merely to document the agent's work process.

When a requirement changes materially, [review the change in meaning](project-documentation.md#review-changes-in-meaning).

When diagnosing context quality, vary one testable factor at a time and record what you observe. Start with the choice of material in the context, then examine required tools and their responses, followed by conflicts between rules. Consider changes to the model or settings only within the authorized scope. Preserve mandatory rules and acceptance criteria even when trying to improve the answer.

After recovery, check how well the summary worked. Did it preserve the goal, constraints, reasons for decisions, unfinished checks and an unambiguous next step? Did work resume without reinvestigating a known cause or revisiting a rejected solution? Correct omissions in the same summary and address confirmed context errors through the existing project process. For significant observations, record the trigger, action and outcome in existing task evidence. There is no need for a separate log for each summary.

Without a comparable baseline, the effect remains NOT_EVALUATED. Report token use, time and gains only when you have measurements and a comparable baseline. Symptoms and session length alone cannot establish what caused an improvement or decline. No separate costly experiment is required.

**Example.** The summary is shorter, but no comparable baseline measurement exists. The agent verifies that the decisions survived and work resumed successfully, fills a gap in the summary and leaves the effect as NOT_EVALUATED.

## Context window management

Before a large read, search or tool response, define the specific question, files in scope, required fields or ranges and a reasonable output limit. Select paths and matches first, then retrieve the relevant excerpts with enough surrounding context. Read the whole file when the task or a mandatory rule requires it. Never omit mandatory rules, contract conditions or acceptance criteria for brevity. Process large independent results in bounded chunks. Limit the combined output of a batch of calls as well.

A truncated or failed tool response cannot establish that the search was complete, that there were no matches or that a check passed. The same applies to an empty response with unconfirmed status or coverage. A successful search can establish the absence of matches only within the scope it covered. Distinguish these cases, flag incomplete results and retrieve the missing range, page or field. If completeness is unknown, keep it unknown. Identify the missing part before reloading an entire dataset with a larger limit. Save a checkpoint summary once large responses have accumulated.

Keep temporary logs and intermediate results in the [current run directory](agent-workflow.md#one-temporary-root-for-all-runs). Bring the conclusion, coverage, decisive excerpts and precise references back into the working context. Create new artifacts only within the authorized scope under the [data transfer rules](data-safety.md#minimal-data-access-and-transfer). Saving a file does not remove earlier output from the context window.

At each phase change, select the sources needed for the new phase while preserving permissions, prohibitions and the reasons for decisions. Avoid rereading unchanged sources unless there is a gap or conflict. Before a dependent action, verify the facts it relies on that may have changed or become stale. A subtask's entire conversation and tool output cannot replace the concise, verified result required by the [delegation rules](agent-workflow.md#planning-and-delegation).

These rules require no new agent, new session, tool disconnection or model change. If context window size or the remaining token count is unavailable, do not invent precise figures.

**Example.** A search returns truncated output. The agent retrieves the required range separately and limits the conclusion to the verified scope without claiming there were no matches.

## Verifying a limited audit

Apply this section only to an [explicitly authorized limited audit](agent-workflow.md#limited-context-audit). The method itself neither schedules a run nor grants permission to start one.

Respect the source count and reading limit chosen for each authorized pass. There is no universal fixed budget. Select sources using metadata and SHA-256 digests. Skip rereading unchanged sources. Leave unchecked paths marked deferred/partial. Mark a source that changes during reading as DEFERRED. Never draw conclusions from a mix of versions.

A limited documentation audit excludes raw sessions, secrets, full logs and user media. It does not run the application, models, external analyzers, tests or builds, or automatically change authoritative requirements or the task queue. Handle domain data and sensitive sources under the [data safety rules](data-safety.md). A background audit cannot replace separately authorized work.

Distinguish a confirmed contradiction from a sign that a source may be stale. The absence of a separate summary file or the age of a file alone does not establish a violation. Include the date, measured audit duration, number and size of sources, fingerprints, coverage, decisive references and gaps. Mark unavailable metrics for token use, main task duration and repeated reads as NOT_AVAILABLE. Without a comparable baseline measurement, mark the effect as NOT_EVALUATED.

Keep copies of the source text out of audit results. If a repeat pass finds no change, issue neither a report nor a routine notification. The authorized project contract specifies how to record measurements, which cursor to use and which projects and exclusions apply.

**Example.** A source changes during a limited pass. The agent records DEFERRED and where to resume, draws no conclusion from the mixed snapshot and keeps the original budget even if that prevents a claim of full coverage.
