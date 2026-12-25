# Agents Workflow

[Русский](https://github.com/SanSan-/agents-workflow/blob/develop/README.md) · **English**

A collection of instructions and skills for AI agents working with code and documentation. It helps agents clarify requirements, choose an approach, verify results, and resume work after a break.

## Getting started

Start with [AGENTS.md](AGENTS.md). The [instruction map](instructions/README.md) explains which rules always apply and which depend on the task. When you copy the kit, keep `AGENTS.md`, `instructions/`, `skills/`, and `tools/` together in the same layout. If your project already has instructions, integrate the rules with its existing requirements.

## Skills

| Task | Skill |
|---|---|
| Choose an algorithm and estimate time and memory costs | [optimization-guidance](skills/optimization-guidance/SKILL.md) |
| Review module boundaries, dependencies, and failure handling | [check-design-patterns](skills/check-design-patterns/SKILL.md) |
| Find inconsistencies in documentation and compare it with the implementation | [project-docs-check](skills/project-docs-check/SKILL.md) |
| Study a source and verify its calculations | [make-book-notes](skills/make-book-notes/SKILL.md) |
| Assess whether a source's recommendations apply to a project | [analyze-project-by-book](skills/analyze-project-by-book/SKILL.md) |
| Investigate and resolve SonarQube findings | [fix-sonar](skills/fix-sonar/SKILL.md) |

For example, when reviewing a payment retry, the agent checks [when it is safe to retry](skills/check-design-patterns/guides/systems/retry-effects.md) and [calculates the maximum number of calls](skills/optimization-guidance/guides/systems/limit-remote-work.md).

You can browse the [algorithm catalog](skills/optimization-guidance/catalog.md) and the [design catalog](skills/check-design-patterns/catalog.md) directly. Command-line search requires Python 3.9 or later. The [Markdown math checker](tools/md_to_pdf/check_math_html.py) also requires Pandoc with `gfm+sourcepos` support.
