"""Search local design guides or display a path in supplied dependency edges."""
import argparse
import json
import re
import sys
from collections import deque
from configparser import ConfigParser, Error as ConfigError
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"\| \[([^\]]+)\]\((guides/([a-z-]+)/([a-z-]+)\.md)\) \| ([^|]+) \| ([^|]+) \|")
STOP = frozenset("a an and at by for from how in of on or the to with".split())


class Guide(NamedTuple):
    title: str
    path: str
    category: str
    id: str
    decision: str
    aliases: str


def read_catalog(root=ROOT):
    entries = {}
    for row in (root / "catalog.md").read_text(encoding="utf-8").splitlines():
        if not row.startswith("| ["):
            continue
        match = ROW.fullmatch(row)
        if not match:
            raise ValueError(f"Malformed catalog row {row}")
        guide = Guide(*match.groups())
        if guide.id in entries or not (root / guide.path).is_file():
            raise ValueError(f"Invalid or duplicate guide {guide.id}")
        entries[guide.id] = guide
    if not entries:
        raise ValueError("Empty catalog")
    return entries


def words(text):
    tokens = re.findall(r"[a-z0-9]+(?:\+[0-9]+)?", text.lower())
    return {w[:-3]+"y" if w.endswith("ies") and len(w)>4 else
            w[:-1] if w.endswith("s") and not w.endswith(("ss", "us", "is")) and len(w)>3 else w
            for w in tokens if w not in STOP}


def search(entries, query):
    terms = words(query)
    if not terms:
        return []
    ranked = []
    for guide in entries.values():
        aliases = [words(t) for t in guide.aliases.split(",")]
        names = words(guide.title + " " + guide.id)
        hits = terms & (names.union(*aliases) | words(guide.decision))
        exact = terms in aliases or terms == words(guide.id)
        if 2 * len(hits) < len(terms):
            continue
        weight = 50 * exact + 10 * len(hits) + 3 * len(names & terms)
        ranked.append((-weight, guide.id, guide))
    return [guide for _, _, guide in sorted(ranked)[:5]]


def dependency_path(source, target, pairs):
    """Return a shortest nonempty directed path, including a cycle for equal endpoints."""
    edges = {}
    for start, end in pairs:
        edges.setdefault(start, []).append(end)
    parent = {source: None}
    queue = deque([source])
    while queue:
        current = queue.popleft()
        for neighbor in edges.get(current, ()):
            if neighbor == target:
                path = [target, current]
                while parent[current] is not None:
                    current = parent[current]
                    path.append(current)
                return path[::-1]
            if neighbor not in parent:
                parent[neighbor] = current
                queue.append(neighbor)
    return []


def parse_edge(value):
    pair = value.split(":")
    if len(pair) != 2 or not all(pair):
        raise argparse.ArgumentTypeError("Use source:target with nonempty names")
    return pair


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("search").add_argument("query")
    actions.add_parser("retrieve").add_argument("ids", help="One ID or comma-separated IDs")
    options = actions.add_parser("list").add_mutually_exclusive_group()
    options.add_argument("-c", "--category")
    options.add_argument("--categories", action="store_true")
    path = actions.add_parser("path", help="Check only the submitted graph")
    path.add_argument("source")
    path.add_argument("target")
    path.add_argument("edges", type=parse_edge, nargs="*")
    args = parser.parse_args()
    if args.action == "path":
        result = dependency_path(args.source, args.target, args.edges)
        print(json.dumps({"path": result, "scope": "supplied edges only"}))
        return
    entries = read_catalog()
    if args.action == "retrieve":
        ids = list(dict.fromkeys(key.strip() for key in args.ids.split(",")))
        for key in ids:
            if key not in entries:
                parser.error(f"Unknown guide {key!r}")
        print("\n\n".join((ROOT / entries[key].path).read_text(encoding="utf-8").rstrip()
                          for key in ids))
        return
    guides = list(entries.values())
    if args.action == "search":
        profile = ConfigParser(interpolation=None)
        try:
            profile.read(Path.home() / ".agents-workflow" / "search.ini", encoding="utf-8")
        except (ConfigError, UnicodeError):
            parser.error("Invalid ~/.agents-workflow/search.ini")
        if profile.has_section("check-design-patterns"):
            for key, extra in profile["check-design-patterns"].items():
                if key in entries and extra:
                    guide = entries[key]
                    entries[key] = guide._replace(aliases=guide.aliases + ", " + extra)
        guides = search(entries, args.query)
    elif args.categories:
        print(json.dumps(sorted({g.category for g in guides})))
        return
    elif args.category:
        guides = [g for g in guides if g.category == args.category]
        if not guides:
            parser.error(f"Unknown category {args.category!r}")
    print(json.dumps([dict(id=g.id, decision=g.decision, path=g.path) for g in guides],
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
