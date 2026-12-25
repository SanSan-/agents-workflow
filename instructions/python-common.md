# Python engineering profile

## Purpose

This profile guides agents working on Python projects that adopt these instructions.
The project's own specification defines application features, constraints, public parameters, and acceptance criteria.
A rule in this profile does not establish that a feature is implemented or require installing libraries or starting a service.

## Scope and ownership

Use the project's engineering appendix and current configuration to identify the Python version, package manager,
dependency sources, additional environments, and commands. This profile does not prescribe a single Python version,
dependency manager, or mandatory analyzer for every project. Keep project-specific constraints and exceptions
in their original project documents. When changing this profile, check it against those documents and active tasks.

The [main instructions](../AGENTS.md) cover language, encoding, and editing boundaries. The
[documentation profile](project-documentation.md) covers project descriptions, the lifecycle of architecture decision
records (ADRs), initial numbering, requirements, and traceability to evidence. See [context management](context-management.md)
for selecting context and saving a checkpoint, and the [agent workflow](agent-workflow.md) for checking the actual
implementation, investigating root causes, and applying general verification criteria. Follow the
[data safety rules](data-safety.md) for authorization, data preservation, network access, external transfers, and secrets.

## Application logic and function size

Reuse the existing application service and domain contracts. When a command-line interface (CLI) and a web interface
offer the same operation, have them call a shared implementation. Separate domain logic, input and output, and
external dependencies as the task requires. See [existing ownership and reuse](agent-workflow.md#existing-ownership-and-reuse)
for general guidance on reuse and limits on adding new layers.

Use 40–50 lines as a rough guide when assessing the cohesion of a function with a single responsibility.
Split functions along lines of responsibility. A line count alone does not justify a split.

Choose the language of comments, docstrings, and log messages according to the [general rule](../AGENTS.md),
including the file's established language. Leave existing log messages unchanged unless specifically asked to edit them.

## Environment and dependencies

Do not automatically switch to `uv`, add a duplicate manifest, or upgrade versions during documentation edits.
Pin new dependencies according to project conventions. Verify changes to the dependency graph separately from text
edits, using the project's environment and commands within the scope of the task.

If the project uses multiple environments, preserve their roles and compatibility boundaries. The contract for each
feature governs model, device, and provider selection, loading, and caching. Distinguish the actual caching, loading,
and CPU fallback mechanisms for each feature. Keep concrete parameters and paths in project instructions and configuration.

## Verification for Python projects

The [general verification rules](agent-workflow.md) govern check order, proportionality, determinism, observable behavior,
and the limits of the evidence. Use the project's engineering appendix to select Python commands and determine when
to enable integration checks.

Routine tests must run without real model weights, users' original files, or paid calls. Enable resource-intensive
checks through the project's explicit opt-in mechanism. Running a model, server, or operational pipeline requires
authorization for that action under the [data safety rules](data-safety.md). A documentation review grants no such permission.

Checking the structure of a specification cannot establish that a Python program ran, that recognition or translation
met quality criteria, that the output was preserved, or that a release occurred. Verify those claims against local
criteria and the [rules for evidence](agent-workflow.md). The project contract defines requirements for reference
outputs, the evaluation corpus, and model comparisons.

## SonarQube analysis

This procedure applies to Python projects that use SonarQube. Run a fresh analysis cycle after changing code within
the scope of analysis. Follow the same procedure when specifically asked to check or fix issues. Documentation
maintenance alone does not require a scan.

Use the project's current analyzer configuration and procedure to determine the project key, server URL, working
environment, launch script, report paths, and numerical coverage thresholds. Keep those settings specific to the project.
If a required setting or analyzer is unavailable, identify the resulting limit on verification. These instructions do
not authorize installing or reconfiguring a server.

Use the designated token source, either `SONAR_TOKEN` in the process environment or a local `.env` file if the procedure
supports it. Keep the token out of analyzer configuration, command text, logs, documentation, reports, and tool output.
The server URL must be an absolute HTTP or HTTPS URL without embedded credentials, query parameters, or a fragment.
Follow the [data safety rules](data-safety.md) for additional limits on data transfers.

Follow the [SonarQube analysis cycle](../skills/fix-sonar/SKILL.md#analysis-cycle). For Python, generate a fresh
coverage report using the project's procedure and run `sonar-scanner` from the working environment. Reading an existing
report without a new analysis cannot verify changed code. After fixes, wait for the new Compute Engine (CE) task
to complete successfully.

Confirm all completion criteria together. The scanner must exit with code `0`, the CE task must reach `SUCCESS`,
and the quality gate must report `OK`. There must be no open issues, including issues with a `SECURITY` impact.
Require zero `bugs`, `vulnerabilities`, `code_smells`, `violations`, duplicated lines, duplicated blocks, and duplication
density. Separately confirm that the scanner imported the fresh coverage report and that coverage meets the required
threshold. Checking `security_hotspots` does not replace checking `SECURITY` issues. In a multilingual project, report
coverage only for code whose coverage report was imported. Coverage metrics and static analysis can have different scopes.

Resolve issues through fixes and fresh analysis. Do not change their status through the API or database.
Do not weaken tests, contracts, security rules, thresholds, or analyzer exclusion policies to pass the quality gate.

Keep results only in local evidence excluded from Git. Record the date and snapshot checked, how the analysis ran,
the CE task ID and status, issues, changed files, checks, metrics, and coverage limitations. For errors or unavailable
checks, retain the actual status, including `NOT_RUN` where applicable. A successful SonarQube analysis does not establish
that the application works, that users accepted it, or that it was released. Do not add entries to the baseline
specification solely to record analyzer runs. For storage and references, follow the guidance on
[technical verification results](project-documentation.md#technical-verification-results).

## Examples

These examples illustrate how to apply the profile. They make no claims about completed checks.

| Situation | How to apply the rule |
|---|---|
| The CLI and web interface perform the same operation. | Keep a shared application service. Each interface passes inputs and presents the result according to its own contract. |
| A function exceeds the guideline of 40–50 lines. | Review its responsibilities and cohesion. Extract an independent operation when the task warrants it. The line count alone does not require another layer. |
| The installation instructions change. | Preserve the Python version, dependencies, and package manager. Editing the text does not require changing the environment. |
| Adding a dependency is authorized. | Pin it according to the project's conventions. Check compatibility of the updated dependency graph with the designated command, separately from documentation validation. |
| A routine test involves an external provider or model. | Use a controlled test double and keep fixtures separate from users' originals. Avoid real weights and paid calls. |
| A check requires a real model. | Use the project's explicit opt-in mechanism and verify that the necessary permissions are in place. Obtain parameters, data sources, and success criteria from the local contract. |
