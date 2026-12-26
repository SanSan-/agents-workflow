import argparse
import json
import re
import sys
from configparser import ConfigParser, Error as ConfigError
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"^\| \[([^]]+)\]\((guides/([\w-]+)/([\w-]+)\.md)\) \| ([^|]+) \| ([^|]+) \|$")
STOP = {"a", "an", "and", "for", "in", "of", "on", "the", "to", "with"}


class Guide(NamedTuple):
    title: str
    path: str
    category: str
    id: str
    description: str
    terms: str


def catalog():
    entries = {}
    for line in (ROOT / "catalog.md").read_text(encoding="utf-8").splitlines():
        match = ROW.fullmatch(line)
        if match:
            guide = Guide(*match.groups())
            if guide.id in entries or not (ROOT / guide.path).is_file():
                raise ValueError(f"Check catalog entry {guide.id}")
            entries[guide.id] = guide
        elif line.startswith("| ["):
            raise ValueError(f"Invalid catalog row {line}")
    if not entries:
        raise ValueError("Empty catalog")
    return entries


def words(text):
    def singular(word):
        if word.endswith("ies") and len(word) > 4:
            return word[:-3] + "y"
        if word.endswith("xes"):
            return word[:-2]
        if len(word) > 3 and not word.endswith(("ss", "us", "is", "bfs", "dfs")):
            return word.removesuffix("s")
        return word

    return {singular(word) for word in re.findall(r"n\+1|[a-z0-9]+", text.lower()) if word not in STOP}


def score(query, guide):
    heading = words(guide.title + " " + guide.id)
    terms = words(guide.terms)
    body = words(guide.description)
    covered = query & (heading | terms | body)
    if not covered or len(covered) * 2 < len(query):
        return 0
    if len(covered) == 1 and len(query) == 2 and not covered & (heading | terms):
        return 0
    phrase = any(query == words(term) for term in guide.terms.split(","))
    return (30 * phrase + 10 * len(covered) + 4 * len(query & heading)
            + 2 * len(query & terms) + len(query & body))


def search(entries, text):
    query = words(text)
    ranked = [(score(query, g), g) for g in entries]
    ranked.sort(key=lambda pair: (-pair[0], pair[1].id))
    return [g for rank, g in ranked[:5] if rank]


def run():
    parser = argparse.ArgumentParser(description="Look up local optimization guides.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("search").add_argument("query")
    commands.add_parser("retrieve").add_argument("ids", help="One ID or comma-separated IDs")
    listing = commands.add_parser("list")
    options = listing.add_mutually_exclusive_group()
    options.add_argument("-c", "--category")
    options.add_argument("--categories", action="store_true")
    args = parser.parse_args()
    entries = catalog()
    if args.command == "retrieve":
        ids = list(dict.fromkeys(key.strip() for key in args.ids.split(",")))
        for key in ids:
            if key not in entries:
                parser.error(f"Unknown guide {key!r}")
        print("\n\n".join((ROOT / entries[key].path).read_text(encoding="utf-8").rstrip()
                          for key in ids))
        return
    guides = list(entries.values())
    if args.command == "search":
        profile = ConfigParser(interpolation=None)
        try:
            profile.read(Path.home() / ".agents-workflow" / "search.ini", encoding="utf-8")
        except (ConfigError, UnicodeError):
            parser.error("Invalid ~/.agents-workflow/search.ini")
        if profile.has_section("optimization-guidance"):
            for key, extra in profile["optimization-guidance"].items():
                if key in entries and extra:
                    guide = entries[key]
                    entries[key] = guide._replace(terms=guide.terms + ", " + extra)
        guides = search(entries.values(), args.query)
    elif args.categories:
        print(json.dumps(sorted({g.category for g in guides})))
        return
    elif args.category:
        guides = [g for g in guides if g.category == args.category]
        if not guides:
            parser.error(f"Unknown category {args.category!r}")
    print(json.dumps([{"id": g.id, "description": g.description} for g in guides],
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    run()
