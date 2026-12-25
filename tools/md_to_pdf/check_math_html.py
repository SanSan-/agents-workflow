from __future__ import annotations

import argparse
import bisect
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
from pathlib import Path
import re
import shutil
import subprocess
from typing import Sequence

UNSAFE_LESS_THAN = re.compile(r"<(?=[A-Za-z/!?])")
SOURCE_RANGE = re.compile(r"(\d+):(\d+)-(\d+):(\d+)")


@dataclass(frozen=True)
class Finding:
    offset: int
    line: int
    column: int
    formula: str


@dataclass(frozen=True)
class FileResult:
    path: Path
    source: bytes
    findings: tuple[Finding, ...] = ()
    parsed: bool = False
    error: str | None = None


def parse_markdown(text: str) -> dict:
    pandoc = shutil.which("pandoc")
    if not pandoc:
        raise ValueError("Для проверки требуется Pandoc с поддержкой gfm+sourcepos")
    process = subprocess.run(
        [pandoc, "--from=gfm+sourcepos", "--to=json"],
        input=text, encoding="utf-8", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if process.returncode:
        raise ValueError(f"Ошибка Pandoc: {process.stderr.strip()}")
    return json.loads(process.stdout)


def math_with_positions(value, position: str | None = None):
    if isinstance(value, dict):
        kind = value.get("t")
        if kind in ("Span", "Div"):
            attributes = dict(value["c"][0][2])
            position = attributes.get("data-pos", position)
        if kind == "Math":
            if position is None:
                raise ValueError("Pandoc не вернул исходные координаты формулы")
            yield value["c"], position
            return
        for child in value.values():
            yield from math_with_positions(child, position)
    elif isinstance(value, list):
        for child in value:
            yield from math_with_positions(child, position)


def column_offset(line: str, column: int) -> int:
    content = line[:-2] if line.endswith("\r\n") else line.removesuffix("\n")
    curr = 1
    for index, char in enumerate(content):
        if char == "\r":
            continue
        if curr == column:
            return index
        curr += 4 - (curr - 1) % 4 if char == "\t" else 1
    if curr == column:
        return len(content)
    raise ValueError(f"Некорректная исходная колонка {column}")


def source_ranges(position: str, lines: list[str], starts: list[int]):
    for part in position.split(";"):
        match = SOURCE_RANGE.fullmatch(part)
        if not match:
            raise ValueError(f"Неизвестный формат исходных координат: {position}")
        first_line, first_col, last_line, last_col = map(int, match.groups())
        if not 1 <= first_line <= last_line <= len(lines):
            raise ValueError(f"Некорректные исходные строки: {position}")
        start = starts[first_line - 1] + column_offset(lines[first_line - 1], first_col)
        end = starts[last_line - 1] + column_offset(lines[last_line - 1], last_col)
        if start > end:
            raise ValueError(f"Обратный диапазон исходных координат: {position}")
        yield start, end


def findings_in_text(text: str) -> list[Finding]:
    if not UNSAFE_LESS_THAN.search(text):
        return []
    lines = text.split("\n")
    lines = [line + "\n" if index + 1 < len(lines) else line for index, line in enumerate(lines)]
    starts, size = [], 0
    for line in lines:
        starts.append(size)
        size += len(line)
    findings: dict[int, Finding] = {}
    for math, position in math_with_positions(parse_markdown(text)):
        ranges = list(source_ranges(position, lines, starts))
        delimiter = "$$" if math[0]["t"] == "DisplayMath" else "$"
        source = "".join(text[start:end] for start, end in ranges)
        if not source.startswith(delimiter) or not source.endswith(delimiter):
            raise ValueError(f"Координаты не совпадают с границами формулы: {position}")
        inner = source[len(delimiter):-len(delimiter)]
        candidates = [inner]
        if math[0]["t"] == "InlineMath" and inner.startswith("`") and inner.endswith("`"):
            candidates.append(inner[1:-1])
        if not any(re.sub(r"\s+", "", part) == re.sub(r"\s+", "", math[1]) for part in candidates):
            raise ValueError(f"Координаты не совпадают с содержимым формулы: {position}")
        for start, end in ranges:
            for match in UNSAFE_LESS_THAN.finditer(text, start, end):
                offset = match.start()
                index = bisect.bisect_right(starts, offset) - 1
                findings[offset] = Finding(offset, index + 1, offset - starts[index] + 1, math[1])
    return sorted(findings.values(), key=lambda item: item.offset)


def fix_text(text: str, findings: Sequence[Finding]) -> str:
    for finding in sorted(findings, key=lambda item: item.offset, reverse=True):
        if not UNSAFE_LESS_THAN.match(text, finding.offset):
            raise ValueError("Текст изменился после проверки; исправление отменено")
        text = text[:finding.offset + 1] + " " + text[finding.offset + 1:]
    return text


def check_file(path: Path) -> FileResult:
    try:
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError("Обнаружен BOM; автоматическое изменение кодировки запрещено")
        text = raw.decode("utf-8")
        findings = tuple(findings_in_text(text))
        return FileResult(path, raw, findings, bool(UNSAFE_LESS_THAN.search(text)))
    except (OSError, ValueError) as error:
        return FileResult(path, b"", error=str(error))


def correct_files(results: Sequence[FileResult]) -> None:
    changed = [item for item in results if item.findings]
    for item in changed:
        if item.path.read_bytes() != item.source:
            raise ValueError(f"Файл изменился после проверки: {item.path}")
    for item in changed:
        if item.path.read_bytes() != item.source:
            raise ValueError(f"Файл изменился после проверки: {item.path}")
        updated = fix_text(item.source.decode("utf-8"), item.findings)
        item.path.write_bytes(updated.encode("utf-8"))


def make_report(results: Sequence[FileResult], fixed: bool) -> dict:
    return {
        "files_scanned": len(results),
        "files_parsed": sum(item.parsed for item in results),
        "files_with_findings": sum(bool(item.findings) for item in results),
        "findings": sum(len(item.findings) for item in results),
        "fixed": fixed,
        "errors": [{"path": str(item.path), "message": item.error} for item in results if item.error],
        "issues": [
            {"path": str(item.path), "line": finding.line, "column": finding.column,
             "offset": finding.offset, "formula": finding.formula}
            for item in results for finding in item.findings
        ],
    }


def print_report(report: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    for issue in report["issues"]:
        formula = " ".join(issue["formula"].split())
        print(f'{issue["path"]}:{issue["line"]}:{issue["column"]}: {formula[:120]}')
    for error in report["errors"]:
        print(f'Ошибка: {error["path"]}: {error["message"]}')
    action = "исправлено" if report["fixed"] else "найдено"
    print(
        f'Проверено статей: {report["files_scanned"]}; '
        f'с проблемой: {report["files_with_findings"]}; {action} вхождений: {report["findings"]}'
    )


def arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Проверяет HTML-опасный знак < только в формулах Markdown через Pandoc",
    )
    parser.add_argument("path", type=Path, help="Путь к файлу Markdown или каталогу со статьями")
    parser.add_argument("--fix", action="store_true", help="Вставить пробел после опасного <")
    parser.add_argument("--json", action="store_true", help="Вывести подробный отчёт в JSON")
    parser.add_argument("--jobs", type=int, default=4, help="Число параллельных разборов (по умолчанию 4)")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs должен быть положительным")
    return args


def main(argv: Sequence[str] | None = None) -> int:
    args = arguments(argv)
    target = args.path.resolve()
    if not target.exists() or not (target.is_dir() or target.suffix.lower() == ".md"):
        print(f"Ошибка: требуется существующий Markdown-файл или каталог: {target}")
        return 2
    files = sorted(target.rglob("*.md")) if target.is_dir() else [target]
    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        results = list(executor.map(check_file, files))
    fixed = False
    if args.fix and not any(item.error for item in results):
        try:
            correct_files(results)
            fixed = True
        except (OSError, ValueError) as error:
            print(f"Ошибка: {error}")
            return 2
    report = make_report(results, fixed)
    print_report(report, args.json)
    if report["errors"]:
        return 2
    return 0 if fixed or not report["findings"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
