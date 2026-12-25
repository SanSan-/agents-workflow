# Keep a refactoring plan accurate across reviews

Use this for a plan, repeated audit or recheck. Read the current record before writing. Use the requested output and project-owned location. A review can be delivered entirely in chat. For an active OpenSpec change, keep actionable work in its `tasks.md` and update the existing plan where the project maintains it. Follow local language and evidence rules. Keep local verification reports out of shared documents and links. Never invent an ID. Keep previous decisions and their proof.

## Match by meaning

Match an existing finding by rule, owning module, stable symbol and offending relationship. Use a durable ID if one exists. A line number locates evidence for a revision. A move or rename calls for checking continuity before splitting or merging findings.

| Observation | Record |
|---|---|
| Same issue at another line | Update the evidence on the same ID and retain history |
| A previously closed issue is reproduced | Reopen it and retain the earlier closure and new counterexample |
| File omitted, check failed or only part of the path tested | Keep the prior disposition and mark this revision unverified |
| Original check succeeds on the intended scope and behavior is preserved | Close with revision, evidence and limits |
| A newly proved independent violation | Create one ID and link every affected file to it |

**Example entry.** D7, ledger, `Invoice.total → storage.internal.Item`. Rule R2 bars internal types in public results. Client compilation now needs an internal package. Owner action is to return a contract type and migrate callers. Reproduce with the public consumer. Close after a clean surface check and unchanged amounts on zero, duplicate and failure cases.

Group by affected file when requested. Include owner, contract, triggering condition, first divergence, consequence, minimal action, failing check or reproducer, and acceptance condition. Separate questions and optional improvements. A report containing no findings still states coverage.

**Verify** a second pass on an unchanged snapshot adds no duplicate tasks. Move a line, omit an owner, resolve one finding, then reintroduce it. For automated regression rules see [build checks](enforce-boundaries.md).
