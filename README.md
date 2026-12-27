# Agents Workflow

[Русский](https://github.com/SanSan-/agents-workflow/blob/develop/README.md) · **English**

A collection of instructions and skills for AI agents working with code and documentation. It helps agents clarify requirements, choose an approach, verify results, and resume work after a break.

## Install and configure the workflow for Codex

[AGENTS.md](AGENTS.md) sets the general rules for the agent. The [instruction map](instructions/README.md) tells the agent which files to read for each task.

First, [set up Codex](https://learn.chatgpt.com/docs/quickstart) to work with a local project. Codex loads instructions and skills separately. If you copy only `skills/` into `.agents/`, Codex can find the skills, but the agent misses the rules for when to use them. Links to the instructions and helper scripts also break.

### 1. Choose where the rules apply

Install the workflow in one repository to try it out or share it with your team. To use the same rules across all your projects, install it in your home directory.

| Scope | Where to copy the files | Where to add the instruction |
|---|---|---|
| One project | `.agents/` at the root of your project repository | `AGENTS.md` at the root of the same repository |
| All your projects | `~/.agents/` | `~/.codex/AGENTS.md` |

Here, `~` stands for your home directory. If you set the `CODEX_HOME` environment variable, use the global `AGENTS.md` in that directory. Codex still looks for your skills in `~/.agents/skills/`.

Choose one scope. Installing the workflow in both locations can cause two skills with the same name to appear in the [Codex skill list](https://learn.chatgpt.com/docs/build-skills).

### 2. Copy the files

[Download the ZIP archive of the en branch](https://github.com/SanSan-/agents-workflow/archive/refs/heads/en.zip) and extract it. Open the `agents-workflow-en` directory and read `AGENTS.md`. Check that the rules fit your project's requirements.

Create `.agents/` in the location you chose. If it already exists, save a backup outside `.agents/` before copying any files.

Copy `AGENTS.md` and the entire `instructions/`, `skills/`, and `tools/` directories into `.agents/`. Compare files with matching names before replacing them. Move personal rules into a separate profile as described in step 4. Keep project requirements in the project's own instructions. Leave unrelated skills in place.

```text
.agents/
├── AGENTS.md
├── instructions/
│   └── README.md
├── skills/
│   └── check-design-patterns/
│       └── SKILL.md
└── tools/
    └── md_to_pdf/
        └── check_math_html.py
```

The diagram shows a selection of files and one of the six skills. Check that `AGENTS.md` sits directly inside `.agents/`. If you copy the entire `agents-workflow-en` folder into `.agents/`, Codex won't find the skills at `.agents/skills/`.

### 3. Load the instructions

When you start Codex at the project root, it reads the [global and project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md). It doesn't automatically read `.agents/AGENTS.md` from there. Add one of the following instructions to the active file. If the file doesn't exist, create it in UTF-8 without a byte order mark.

**For one project**, add this instruction to `AGENTS.md` at the repository root.

```markdown
Before starting work, read .agents/AGENTS.md at the repository root and follow its instructions.
Resolve links within the workflow relative to the file containing each link.
```

**For all projects**, add this instruction to your global `AGENTS.md`.

```markdown
Before starting work, read ~/.agents/AGENTS.md in the user's home directory and follow its instructions.
Resolve links within the workflow relative to the file containing each link.
```

If a nonempty `AGENTS.override.md` sits alongside the selected `AGENTS.md`, Codex reads only `AGENTS.override.md` in that directory. In the override, tell the agent to read and follow the adjacent `AGENTS.md`. For a global example, see [Apply personal preferences from the first message](#apply-personal-preferences-from-the-first-message). You can leave `config.toml` unchanged.

### 4. Separate personal preferences from project rules

Store personal rules in `~/.agents-workflow/preferences.md`, outside the installed files. Project and home installations read the same profile. If the file is absent, the general rules apply. To organize preferences by task, specify when the agent should read each additional file. In this example, the agent reads `review.md` from the profile directory when reviewing documentation.

```markdown
When reviewing documentation, read the [editing guidelines](review.md).
```

Personal preferences can refine the general rules within the project's requirements and the permissions you grant. Include only rules that apply to you. Specify which projects each rule covers. Keep passwords, tokens, and access keys out of these files.

To add English search phrases, create `~/.agents-workflow/search.ini`. Use the skill name as the section heading. Put the guide ID to the left of the equals sign and the extra phrases on the right, separated by commas.

```ini
[check-design-patterns]
retry-effects = repeat delivery

[optimization-guidance]
stream-io = export chunks, import chunks
```

The `search` command uses these phrases alongside the catalog keywords. It skips IDs that are missing from the catalog. The `list` and `retrieve` commands use the shared catalog.

In the project's root `AGENTS.md`, state where to find the specifications, how to run checks, and which actions require approval. These rules stay in place when you update the files in `.agents/`.

For example, a project that processes payments needs to account for a lost response from the bank.

```markdown
When changing the handler in src/payments/, check its behavior against docs/payments.md.
Test what happens when the bank processes a payment but the client receives no response.
Resending the same request must not charge the customer twice.
Use only the test environment for this check.
```

#### Apply personal preferences from the first message

The agent normally opens `preferences.md` when it follows the workflow's [AGENTS.md](AGENTS.md). By then, it may have sent an introductory message. To give Codex your preferences at startup, create a symbolic link named `AGENTS.override.md` in the Codex home directory pointing to `~/.agents-workflow/preferences.md`.

The default link path is `~/.codex/AGENTS.override.md`. If you set `CODEX_HOME`, create the link in that directory. One link covers all installations. Codex receives the profile in every project. Keep both the link and the profile outside the repository.

Put any rules for the first message directly in the profile. Rules in separate files become available only after the agent reads them. Add these lines at the top of the profile.

```markdown
Apply my preferences from the first message, including any introductory message.
Resolve links in this profile relative to ~/.agents-workflow/.
Before starting work, read and follow AGENTS.md in the Codex home directory
(CODEX_HOME or ~/.codex/) if the file exists. If you already received this profile,
read it again only if it changes.
```

For a home installation, the agent will read the instruction from step 3 in the global `AGENTS.md`. If you use the workflow in only one project, keep that instruction at the project root.

If your global `AGENTS.override.md` already points to the profile, skip the command. If another file or link exists there, back it up, move the rules you need into your profile, and verify them. Then rename the old `AGENTS.override.md`.

Run this command in Windows PowerShell 5.1 with Python 3.9 or later. On Linux and macOS, replace `py -3` with `python3`.

```powershell
py -3 -B -X utf8 -c "
import os
from pathlib import Path

home = Path.home()
profile = home / '.agents-workflow' / 'preferences.md'
codex = Path(os.getenv('CODEX_HOME') or home / '.codex')
if not profile.read_text(encoding='utf-8').strip():
    raise SystemExit(profile)
codex.mkdir(parents=True, exist_ok=True)
(codex / 'AGENTS.override.md').symlink_to(profile)
"
```

The command requires a nonempty profile and leaves any existing file in place. On Windows, you may need Developer Mode or permission to create symbolic links. After editing `preferences.md`, start a new session. You can keep the same link.

### 5. Verify the installation

If you linked the profile, temporarily add the rule “Start your first message, including any introductory message, with `TEST-42`” to `preferences.md` only. Open the project in Codex and start a new session at the repository root.

To **verify the instructions**, send this prompt without mentioning the marker.

> Leave all files unchanged. Give me the path to the file with the general rules for the agent. Which three files does the instruction map require you to read for every task?

If you added the test rule, check that the first agent message starts with `TEST-42`. After the check, remove the test line and start a new session.

Check that the path to `.agents/AGENTS.md` matches your installation. The answer should name three files under `instructions/` — `agent-workflow.md`, `context-management.md`, and `data-safety.md`. If the agent sees only the project rules, check the path in the instruction you added and look for `AGENTS.override.md`.

Open the **skill list** under Skills in the desktop app or enter `/skills` in Codex CLI. Look for the [six skills](#skills). If a skill is missing, check the path `.agents/skills/<skill-name>/SKILL.md`. Make sure the skill isn't disabled in `config.toml`. If the list hasn't refreshed, restart Codex.

**Catalog search** from the command line requires Python 3.9 or later. You can read the [algorithm catalog](skills/optimization-guidance/catalog.md) and the [design catalog](skills/check-design-patterns/catalog.md) without Python.

To test the search, change to the `.agents/` directory where you installed the workflow and run this command in Windows PowerShell 5.1.

```powershell
py -3 -B -X utf8 skills/check-design-patterns/scripts/design.py search "retry timeout"
```

On Linux and macOS, replace `py -3` with `python3`. The first result should be `retry-effects`. The [Markdown math checker](tools/md_to_pdf/check_math_html.py) also requires Pandoc with `gfm+sourcepos` support.

### Update or remove the workflow

**From a Git checkout.** Run the [update script](scripts/sync_workflow.py) from the repository root on the `en` branch. You need Git and Python 3.9 or later. The first command previews changes to `~/.agents/`. The second applies them.

```powershell
py -3 -B -X utf8 scripts/sync_workflow.py .agents
py -3 -B -X utf8 scripts/sync_workflow.py .agents --apply
```

If you already have full installations in both `~/.codex/` and `~/.agents/`, specify both directories as `.codex .agents`. If `~/.codex/AGENTS.md` only points to the workflow, update `~/.agents/` alone. The script resolves both names relative to your home directory regardless of `CODEX_HOME`.

The script gets the list of workflow files from the Git index and reads their contents from disk, including uncommitted edits. If Git converted LF to CRLF on checkout, the script restores LF in the installed copy. Before replacing files, it backs up the previous versions in a separate directory under `~/.agents-workflow/backups/`. It skips unchanged files and preserves your personal profile, the `AGENTS.override.md` link, `config.toml`, and additional skills. Updates overwrite edits made directly in the installed workflow files. Files removed from the workflow remain in the installation. Run the preview again to confirm that there are no pending changes.

**From an archive or in a project directory.** Download a fresh archive from the same branch. Update `AGENTS.md`, `instructions/`, `skills/`, and `tools/` together. Preserve unrelated files in the installation directory. Repeat the checks in a new session.

To stop loading the profile at startup, remove only the `AGENTS.override.md` symbolic link you created. Keep `preferences.md`. If you previously used another `AGENTS.override.md`, restore it from your backup. Otherwise, Codex will read the global `AGENTS.md` in the next session if it exists. The workflow can still load your profile while working.

To remove the workflow, delete the instruction from every file you added it to. Remove only the workflow's files from `.agents/`. If you merged files, remove just the sections added during installation. If you replaced existing files, compare them with your backup and restore any changes you need.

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
