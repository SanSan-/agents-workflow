"""Только чтение. Структура и места для смысловой проверки требований OpenSpec."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path


HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(\x60{3,}|~{3,})(.*)$")
STEP = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?(WHEN|THEN)\b(?:\*\*)?\s*:?\s*(.*)$")
ROLES = {
    "поведение": r"\b(?:поведени|behavior|возвраща|отклоня|запрещ|допуска|сохраня|переда|принима|отправля|публику|выда[её]|returns?|rejects?|sends?|stores?|accepts?)",
    "архитектура": r"\b(?:architecture|архитектур|владел|принадлеж|модул(?:ь|я|ем|ю|е|и|ей|ях|ям|ями)\b|компонент|интерфейс|слой\b|owner\b|module\b|component\b|interface\b)",
    "алгоритм": r"\b(?:алгоритм|вычисл|формул|сортир|итераци|псевдокод|пошагов|algorithm|calculat|sorts?\b|iterate)",
    "история": r"\b(?:(?:ранее|раньше|прежде) (?:было|использовал|работал|применял|действовал|хранени)|истори[яию] решени|изначально|по решению (?:владельца|команды|от \d)|было решено|решили\b|заменили|previously\b|used to\b|we decided\b|originally\b)",
    "исключение": r"\b(?:кроме\b|за исключением|исключени|только если|если же\b|иначе\b|исключая|unless\b|except\b|otherwise\b)",
    "проверка": r"\b(?:тестир|тест(?:ы|а|ов|ом|е)?\b|запусти\w* (?:команд|проверк|тест)|запускать тест|тестов\w+ (?:запуск|прогон)|pytest|mvn\b|junit|test[s]?\b|testing\b)",
    "приёмка": r"\b(?:при[её]мк|критери\w+ (?:закрытия|успеха|завершения)|финансов\w+ результат|денежн\w+ итог|pnl\b|acceptance\b|profit\b)",
}


def markup(lines):
    """Не интерпретировать заголовки и шаги внутри примеров кода."""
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
    """Подсказки для чтения, включая короткие блоки. Решение принимает рецензент."""
    if len(roles) >= 3 or ("история" in roles and len(roles) >= 2) or (
        "проверка" in roles and roles & {"поведение", "приёмка", "алгоритм", "архитектура"}
        and re.search(r"\b(?:запусти|перед |выполни|провед|команд|прогон|run |execute |pytest|mvn)", text, re.I)
    ):
        yield " + ".join(sorted(roles))
    if len(set(re.findall(r"\x60[1-5]\d\d\x60", text))) >= 3:
        yield "проверить независимые исходы"
    if any(len(line) > 500 and re.match(r"^\s*[-*+]\s+\*\*(?:WHEN|THEN|AND)\*\*", line)
           for line in text.splitlines()):
        yield "длинный шаг — проверить, нет ли нескольких условий"


def conditional_failure(steps):
    """Отличать общий отказ для нескольких операций от перечня граничных значений."""
    choices = any(re.search(r"\b(?:или|либо|or)\b", value, re.I)
                  for kind, value in steps if kind == "WHEN")
    return choices and any(
        re.search(r"(?:^|[.!?]\s+)(?:при (?:расхождении|несовпадении|ошибке|отказе|конфликте)\b"
                  r"|если [^.]*?\bне совпад|on (?:a )?(?:mismatch|failure|error)\b|if [^.]*?\bfails\b)", value, re.I)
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
        if not query or kind != "разбор" or line in matched:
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
                report(pos, "ошибка", f"повтор или неверный заголовок {title}")
            requirements[key] = pos, scenarios
            stats["требования"] += 1
            stats["максимум"] = max(stats["максимум"], len(body))
            if len(body) > 500:
                report(pos, "длина", f"{len(body)} — {title}")
            if not body or following != "scenario":
                report(pos, "ошибка", f"нет описания или сценария — {title}")
        else:
            stats["сценарии"] += 1
            if not owner or title in scenarios or not re.fullmatch(r"Scenario:\s*\S.*", title):
                report(pos, "ошибка", f"владелец, повтор или неверный заголовок {title}")
            scenarios.add(title)
            steps = [m.groups() for _, line in markup(lines[pos:end]) if (m := STEP.match(line)) and m[2]]
            if not steps or steps[0][0] != "WHEN" or not any(k == "THEN" for k, _ in steps):
                report(pos, "ошибка", f"проверить WHEN и THEN — {title}")
            if conditional_failure(steps):
                report(pos, "разбор", f"проверить последствия отказа для каждой альтернативы WHEN — {title}")
        if pos in matched:
            stats["совпадения"] += 1
            print(f"{path}:{pos} {owner} " + (title if kind == "scenario" else ""))
        roles = categories(body)
        combined.update(roles)
        for hint in signals(body, roles):
            report(pos, "разбор", f"{hint} — {title}")
        if kind == "scenario" and re.fullmatch(
            r"Scenario:\s*(пример|проверка|тест|ошибка|отказ|сценарий|test|example|failure)\s*\d*", title, re.I
        ):
            report(pos, "разбор", f"уточнить условие в заголовке — {title}")
        if owner and following != "scenario" and len(combined) >= 4 and combined != roles:
            report(start_owner, "разбор", f"всё требование — {owner} — {', '.join(sorted(combined))}")
    if not requirements and not any(k == "section" and h in {"REMOVED", "RENAMED"} for _, k, h in blocks):
        report(1, "ошибка", "нет требований OpenSpec")
    stats["файлы"] += 1
    return requirements


def compare_modified(index, stats):
    """При замене требования общие сценарии должны остаться у своего владельца."""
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
                stats["ошибка"] += 1
                print(f"{path}:{line} [ошибка] MODIFIED — {title} — пропущен {missing} "
                      f"({base}:{original_line})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="основные спецификации и открытые изменения")
    parser.add_argument("--find", type=str.casefold, help="поиск условия в заголовке или тексте")
    parser.add_argument("files", type=Path, nargs="*")
    args = parser.parse_args()
    if args.all == bool(args.files):
        parser.error("задайте --all или конкретные файлы")
    files = set(args.files)
    if args.all:
        files.update(Path("openspec/specs").glob("*/spec.md"))
        files.update(p for p in Path("openspec/changes").glob("*/specs/*/spec.md")
                     if p.parts[-4].casefold() != "archive")
    if not files:
        parser.error("проверьте корень проекта, файлы не найдены")
    stats = Counter()
    index = {}
    for path in sorted(files):
        try:
            index[path.absolute()] = inspect_file(path, stats, args.find)
        except (OSError, UnicodeError) as exc:
            print(f"{path} — {exc}", file=sys.stderr)
            return 2
    compare_modified(index, stats)
    keys = ["файлы", "требования", "сценарии", "максимум", "длина", "ошибка", "разбор"]
    if args.find:
        keys.append("совпадения")
    print(", ".join(f"{k}={stats[k]}" for k in keys))
    return int(bool(stats["длина"] or stats["ошибка"]))


if __name__ == "__main__":
    sys.exit(main())
