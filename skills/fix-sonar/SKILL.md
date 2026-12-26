---
name: fix-sonar
description: Analyze a project in SonarQube, resolve findings and duplication, and verify coverage and the quality gate. Use when the user asks for analysis or remediation, or when project rules require a SonarQube check.
---

# Analyze a project in SonarQube

When using this skill directly, check `~/.agents-workflow/preferences.md` if present. Apply only the rules for the current task and project.

## Scope

Start with a fresh analysis when assessing the current state. If the user only asks for a review of an existing report, describe its scope and limitations. An earlier run covers only the revision it analyzed.

Determine the scope from the request and the project rules. The user may specify a module, directory, file, issue, severity, report, or command. If the scope is unrestricted, check the whole project. Distinguish the scope of fixes from that of final verification. A module result alone cannot establish the status of the project.

## Preparation

1. Read the [agent workflow](../../instructions/agent-workflow.md), [data safety rules](../../instructions/data-safety.md), and target project instructions. If the project uses OpenSpec, check the current requirements and related change.
2. Use project configuration to identify the project key, server URL, branch or pull request, working directory, analysis command, coverage report, and required quality criteria. For Python, follow the [Python profile](../../instructions/python-common.md#sonarqube-analysis). Keep settings specific to their project.
3. Verify permission to build, test, and send results to the selected server. Use the project's approved credential mechanism. Keep secrets out of output, commands, reports, and repository files. If configuration is missing, identify the checks that cannot run.

## Analysis cycle

### 1. Run tests and analysis

Generate a fresh coverage report, run the scanner, and check the exit code at each stage. If the build or tests fail, determine why, address the cause within scope, and repeat the check. Keep tests enabled.

For a project with Maven Wrapper, SonarQube, and JaCoCo configured, the following example runs the full build from the project root in Windows PowerShell 5.1.

```powershell
.\mvnw.cmd --% -f pom.xml clean install sonar:sonar
```

This example runs tests and analysis in the same Maven build. Verify that the scanner imported the JaCoCo report from this build. For an intermediate check, you may run `install sonar:sonar` without `clean` if project rules allow it and you have verified that the report is current. Do not add `-DskipTests=true`.

### 2. Wait for server processing

Obtain the SonarQube Compute Engine (CE) task ID from the scanner output or the current run's `report-task.txt`. The scanner configuration determines the file location. Wait for the task to reach a terminal status.

- On `SUCCESS`, verify that the analysis ID and scope match the request.
- On `FAILED` or `CANCELED`, investigate the cause. The result remains unverified until processing succeeds.

### 3. Check the results

After processing succeeds, check the quality gate, open issues, security impact, duplication, and coverage. Use the interface supported by the installed SonarQube version and review all result pages. Keep the project and branch consistent across requests. If another run has replaced the current result, verify which data still belongs to the requested analysis.

- Use `api/issues/search` for issues. If the server supports `impactSoftwareQualities=SECURITY`, use it in a separate query for all unresolved security issues. The `security_hotspots` metric cannot establish that result.
- Use `api/measures/component` or `api/measures/component_tree` for metrics. Check `bugs`, `vulnerabilities`, `code_smells`, `violations`, `duplicated_lines`, `duplicated_blocks`, `duplicated_lines_density`, and coverage. Check new code separately when the project requires it.
- If data is missing or disagrees with the server UI, verify the analysis, filters, permissions, and completeness of the response. Never interpret an unavailable metric as zero. Database and infrastructure access require separate justification and authorization.

### 4. Fix issues and repeat

When authorized to fix issues, read the rule, current implementation, and related tests. For duplication, identify the exact files and blocks first. Extract shared logic only if it preserves responsibility boundaries. Respect the project's architecture and performance requirements. Do not weaken checks, thresholds, or safety rules, broaden exclusions to pass the analysis, or change issue statuses through the API or database.

Verify the changed behavior and adjacent scenarios. After each group of fixes, repeat the cycle from step 1. If a fix falls outside the task or could break a contract, explain why and leave the issue open.

## Completion criteria

Perform the full final check required by the project. In the Maven example, rerun `clean install sonar:sonar` and confirm `BUILD SUCCESS`. Verification requires scanner success, CE status `SUCCESS`, quality gate `OK`, import of a fresh coverage report, and coverage at or above the agreed threshold.

When asked to eliminate all findings and duplication, confirm zero open issues, including `SECURITY`, and zero values for all listed defect and duplication counts and the percentage of duplicated lines. For Python, follow the mandatory conditions in the [Python profile](../../instructions/python-common.md#sonarqube-analysis).

Keep commands, task IDs and statuses, baseline and final metrics, the scope of testing, issues resolved, and limitations under the [verification evidence rules](../../instructions/project-documentation.md#technical-verification-results). Briefly report the changed files, checks performed, final metrics, and remaining limitations.
