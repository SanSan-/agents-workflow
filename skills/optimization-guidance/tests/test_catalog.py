import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "guidance.py"
SPEC = importlib.util.spec_from_file_location("guidance", CLI)
GUIDANCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GUIDANCE)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(CLI), *args],
        capture_output=True, check=True, encoding="utf-8", timeout=20,
    ).stdout


class LookupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = GUIDANCE.catalog()

    def assert_first(self, query, expected):
        matches = GUIDANCE.search(self.entries.values(), query)
        self.assertTrue(matches, query)
        self.assertEqual(expected, matches[0].id, query)

    def test_every_article_registered_once(self):
        files = {p.relative_to(ROOT).as_posix() for p in (ROOT / "guides").rglob("*.md")}
        self.assertEqual(files, {item.path for item in self.entries.values()})
        self.assertEqual(len(files), len(self.entries))
        for key, entry in self.entries.items():
            source = (ROOT / entry.path).read_text(encoding="utf-8")
            self.assertEqual("# " + entry.title, source.splitlines()[0], key)

    def test_declared_phrases_rank_first(self):
        for key, entry in self.entries.items():
            for phrase in entry.terms.split(","):
                self.assert_first(phrase.strip(), key)

    def test_queries_from_tasks(self):
        queries = {
            "revise last reading smoothing": "revise-series",
            "share overlapping history across consumers": "share-event-history",
            "sum distinct count squares over subarrays": "update-range-moments",
            "count requests per record": "budget-external-calls",
            "test quality of a beam": "verify-state-merges",
            "rescan the left border": "avoid-prefix-rescans",
            "track previous occurrence": "index-frequencies",
            "validate versions cache invalidation": "share-cache-loads",
            "check cache version": "share-cache-loads",
            "slow subscribers": "bound-subscriber-lag",
            "cancel active task": "bound-queues",
            "release buffer after last use": "bound-queues",
            "send notifications": "bound-subscriber-lag",
            "notify listeners": "budget-external-calls",
            "filter line pairs": "filter-candidates",
            "costly sort priority": "order-events",
            "compare DP passes": "search-penalties",
            "interleaved parity differences": "search-penalties",
            "estimate slope using adjacent prices": "search-penalties",
            "repeated upper bound sorted prices": "index-sorted-boundaries",
            "many thresholds on same sorted list": "index-sorted-boundaries",
            "repeated binary searches on fixed keys": "index-sorted-boundaries",
            "bounded DFS fallback": "filter-path-suffixes",
            "word search without repeating cells": "filter-path-suffixes",
            "check if graph spells a label sequence": "filter-path-suffixes",
            "carry bits across grid words": "pack-reachability",
            "failed search under extra obstacles": "prune-search",
            "combine reasons for failure": "prune-search",
            "compare minimum timings": "compare-performance",
            "measure how often fallback runs": "compare-performance",
            "compare speed after tuning threshold": "compare-performance",
            "digit sum range": "count-integer-properties",
            "remote timeout budget": "limit-remote-work",
            "update pair scores": "update-incrementally",
            "batch SQL reads": "batch-reads",
            "measure latency": "compare-performance",
            "sliding window": "sliding-windows",
            "range sum query": "prefix-queries",
        }
        for query, key in queries.items():
            self.assert_first(query, key)
        for phrase in ("the to with", "qqq xxxy"):
            self.assertFalse(GUIDANCE.search(self.entries.values(), phrase))

    def test_cli_returns_the_requested_articles(self):
        keys = ["revise-series", "share-event-history", "budget-external-calls"]
        result = json.loads(run_cli("search", "replace last sample"))
        self.assertEqual(keys[0], result[0]["id"])
        text = run_cli("retrieve", ",".join(keys + [keys[0]]))
        expected = [(ROOT / self.entries[key].path).read_text(encoding="utf-8").rstrip()
                    for key in keys]
        self.assertEqual("\n\n".join(expected), text.rstrip())

    def test_local_links_and_anchors(self):
        for page in ROOT.rglob("*.md"):
            text = page.read_text(encoding="utf-8")
            self.assertFalse(text.startswith("\ufeff"), page)
            self.assertEqual(0, text.count("```") & 1, page)
            prose = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.DOTALL)
            for href in re.findall(r"\[[^]\n]*\]\(([^)\n]+)\)", prose):
                if href.startswith(("http://", "https://")):
                    continue
                path, _, anchor = href.partition("#")
                target = (page.parent / path).resolve() if path else page
                self.assertTrue(target.is_file(), (page, href))
                if anchor:
                    body = target.read_text(encoding="utf-8")
                    titles = re.findall(r"^#+ (.+)$", body, re.MULTILINE)
                    anchors = [re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                               for title in titles]
                    self.assertIn(anchor, anchors, (page, href))
