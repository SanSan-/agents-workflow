"""Check OpenSpec structure and flag requirements for manual review without modifying files."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path


HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(\x60{3,}|~{3,})(.*)$")
STEP = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?(WHEN|THEN)\b(?:\*\*)?\s*:?\s*(.*)$")
ROLES = {
    "behavior": (
        r"\b(?:behaviou?rs?|returns?|rejects?|forbids?|allows?|stores?|saves?|pass(?:es)?|"
        r"accepts?|sends?|publish(?:es)?|issues?)\b"
    ),
    "architecture": r"\b(?:architectur\w*|owners?|ownership|owns?|belongs?|modules?|components?|interfaces?|layers?)\b",
    "algorithm": r"\b(?:algorithms?|calculat\w*|computes?|formulas?|sort(?:s|ing)?|iterat\w*|pseudocode|step[- ]by[- ]step)\b",
    "history": r"\b(?:previously|used to|we decided|originally|formerly|decision history|it was decided|we replaced|by decision of)\b",
    "exception": r"\b(?:unless|except|exceptions?|only if|otherwise|excluding|apart from)\b",
    "testing": r"\b(?:tests?|testing|(?:run|execute) (?:the )?(?:command|checks?)|pytest|mvn|junit)\b",
    "acceptance": r"\b(?:acceptance|(?:success|completion|closure) criteria|financial results?|monetary totals?|pnl|profit)\b",
}


def markup(lines):
    """Ignore headings and steps inside fenced code blocks."""
    fence = None
    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if marker:
            token, tail = marker.groups()
            if fence is None:
                fence = token
            elif token.startswith(fence) and not tail.strip():
                fence = None
            continue
        if fence is None:
            yield index, line


def sections(lines):
    group = ""
    for start, line in markup(lines):
        match = HEADING.match(line)
        if not match:
            continue
        depth, heading = len(match[1]), match[2].strip()
        if depth <= 2:
            group = heading.partition(" ")[0].upper()
            yield start, "section", group
        elif group not in {"REMOVED", "RENAMED"}:
            if depth == 3:
                yield start, "requirement" if heading.startswith("Requirement:") else "other", heading
            elif depth == 4:
                yield start, "scenario", heading
    yield len(lines), "end", ""


def categories(text):
    return {key for key, pattern in ROLES.items() if re.search(pattern, text, re.I)}


def signals(text, roles):
    """Suggest passages to review, including short ones. Leave the decision to the reviewer."""
    if len(roles) >= 3 or ("history" in roles and len(roles) >= 2) or (
        "testing" in roles and roles & {"behavior", "acceptance", "algorithm", "architecture"}
        and re.search(r"\b(?:run|before|execute|perform|command|pytest|mvn)\b", text, re.I)
    ):
        yield " + ".join(sorted(roles))
    if len(set(re.findall(r"\x60[1-5]\d\d\x60", text))) >= 3:
        yield "check for independent outcomes"
    if any(len(line) > 500 and re.match(r"^\s*[-*+]\s+\*\*(?:WHEN|THEN|AND)\*\*", line)
           for line in text.splitlines()):
        yield "long step — check for multiple conditions"


def conditional_failure(steps):
    """Distinguish a failure shared by several operations from a list of boundary values."""
    choices = any(re.search(r"\bor\b", value, re.I)
                  for kind, value in steps if kind == "WHEN")
    return choices and any(
        re.search(r"(?:^|[.!?]\s+)(?:on (?:an? )?(?:mismatch|failure|error|conflict)\b"
                  r"|if [^.]*?\b(?:fails?|does not match|do not match)\b)", value, re.I)
        for kind, value in steps if kind == "THEN"
    )


def inspect_file(path, stats, query):
    raw = path.read_text(encoding="utf-8")
    lines = raw.lstrip("\ufeff").splitlines()
    blocks = list(sections(lines))
    owner = None
    start_owner = 1
    group = ""
    requirements = {}
    scenarios = set()
    combined = set()
    matched = set()

    def report(line, kind, message):
        stats[kind] += 1
        if not query or kind != "review" or line in matched:
            print(f"{path}:{line} [{kind}] {message}")

    for (start, kind, title), (end, following, _) in zip(blocks, blocks[1:]):
        pos = start + 1
        if kind == "other":
            owner = None
            continue
        if kind == "section":
            group, owner = title, None
            continue
        body = "\n".join(lines[pos:end]).strip()
        if query and query in (title + "\n" + body).casefold():
            matched.add(pos)
        if kind == "requirement":
            owner = title
            start_owner = pos
            combined.clear()
            scenarios = set()
            key = group, title
            if key in requirements or not re.fullmatch(r"Requirement:\s*\S.*", title):
                report(pos, "error", f"duplicate or invalid heading: {title}")
            requirements[key] = pos, scenarios
            stats["requirements"] += 1
            stats["max_length"] = max(stats["max_length"], len(body))
            if len(body) > 500:
                report(pos, "length", f"{len(body)} — {title}")
            if not body or following != "scenario":
                report(pos, "error", f"missing description or scenario — {title}")
        else:
            stats["scenarios"] += 1
            if not owner or title in scenarios or not re.fullmatch(r"Scenario:\s*\S.*", title):
                report(pos, "error", f"missing parent, duplicate or invalid heading: {title}")
            scenarios.add(title)
            steps = [m.groups() for _, line in markup(lines[pos:end]) if (m := STEP.match(line)) and m[2]]
            if not steps or steps[0][0] != "WHEN" or not any(k == "THEN" for k, _ in steps):
                report(pos, "error", f"check WHEN and THEN steps — {title}")
            if conditional_failure(steps):
                report(pos, "review", f"check the failure outcome of each WHEN alternative — {title}")
        if pos in matched:
            stats["matches"] += 1
            print(f"{path}:{pos} {owner} " + (title if kind == "scenario" else ""))
        roles = categories(body)
        combined.update(roles)
        for hint in signals(body, roles):
            report(pos, "review", f"{hint} — {title}")
        if kind == "scenario" and re.fullmatch(
            r"Scenario:\s*(?:example|check|test|error|failure|scenario)\s*\d*", title, re.I
        ):
            report(pos, "review", f"specify the condition in the heading — {title}")
        if owner and following != "scenario" and len(combined) >= 4 and combined != roles:
            report(start_owner, "review", f"entire requirement — {owner} — {', '.join(sorted(combined))}")
    if not requirements and not any(k == "section" and h in {"REMOVED", "RENAMED"} for _, k, h in blocks):
        report(1, "error", "no OpenSpec requirements found")
    stats["files"] += 1
    return requirements


def compare_modified(index, stats):
    """Check that a replacement keeps shared scenarios under the same requirement."""
    for path, requirements in index.items():
        if not path.match("openspec/changes/*/specs/*/spec.md"):
            continue
        base = path.parents[4] / "specs" / path.parent.name / "spec.md"
        if base not in index:
            continue
        for (group, title), (line, names) in requirements.items():
            if group != "MODIFIED":
                continue
            current = index[base].get(("REQUIREMENTS", title))
            if current is None:
                continue
            original_line, original_names = current
            for missing in sorted(original_names - names):
                stats["error"] += 1
                print(f"{path}:{line} [error] MODIFIED — {title} — missing {missing} "
                      f"({base}:{original_line})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="check baseline specifications and active changes")
    parser.add_argument("--find", type=str.casefold, help="find a condition in a heading or its body")
    parser.add_argument("files", type=Path, nargs="*")
    args = parser.parse_args()
    if args.all == bool(args.files):
        parser.error("specify either --all or individual files")
    files = set(args.files)
    if args.all:
        files.update(Path("openspec/specs").glob("*/spec.md"))
        files.update(p for p in Path("openspec/changes").glob("*/specs/*/spec.md")
                     if p.parts[-4].casefold() != "archive")
    if not files:
        parser.error("no files found, check the project root")
    stats = Counter()
    index = {}
    for path in sorted(files):
        try:
            index[path.absolute()] = inspect_file(path, stats, args.find)
        except (OSError, UnicodeError) as exc:
            print(f"{path} — {exc}", file=sys.stderr)
            return 2
    compare_modified(index, stats)
    keys = ["files", "requirements", "scenarios", "max_length", "length", "error", "review"]
    if args.find:
        keys.append("matches")
    print(", ".join(f"{k}={stats[k]}" for k in keys))
    return int(bool(stats["length"] or stats["error"]))


if __name__ == "__main__":
    sys.exit(main())
