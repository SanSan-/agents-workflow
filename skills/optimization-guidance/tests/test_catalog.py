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
            "all candidates pass": "filter-candidates",
            "break even prefilter": "filter-candidates",
            "compare screening cost with exact checks": "filter-candidates",
            "costly sort priority": "order-events",
            "nonnegative integer division": "optimize-hot-loops",
            "check Java integer rounding": "optimize-hot-loops",
            "check median overflow": "search-boundaries",
            "first true index": "search-boundaries",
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

    def test_each_cost_row_names_its_own_guide(self):
        examples = {
            "SKILL.md": ("prefix-queries", "prefix-queries", "stream-io", "prefix-queries"),
            "guides/design/filter-candidates.md": (
                "filter-candidates", "filter-candidates", "stream-io", "filter-candidates"),
            "guides/algorithms/search-penalties.md": (
                "search-penalties", "search-boundaries", "search-penalties", "search-penalties"),
            "guides/runtime/compare-performance.md": (
                "compare-performance", "compare-costs", "stream-io", "compare-performance"),
        }
        for page, expected in examples.items():
            with self.subTest(page=page):
                lines = (ROOT / page).read_text(encoding="utf-8").splitlines()
                start = next(i for i, line in enumerate(lines) if line.startswith("| Operation and guide |"))
                rows = lines[start + 2:start + 6]
                self.assertEqual(4, len(rows))
                for row, operation, guide in zip(rows, ("Prepare", "Process", "Deliver", "Total"), expected):
                    label, decision, time, space = (cell.strip() for cell in row.strip("|").split("|"))
                    self.assertTrue(label.startswith(operation), label)
                    self.assertIn(guide, self.entries)
                    ids = label.split("`")[1::2]
                    self.assertIn(guide, ids, label)
                    self.assertFalse(set(ids).difference(self.entries))
                    self.assertTrue(decision and time and space)

    def test_search_growth_and_per_call_cost_each_identify_the_guide(self):
        key = "prune-search"
        lines = (ROOT / self.entries[key].path).read_text(encoding="utf-8").splitlines()
        for marker in ("O(qw)", "2^(d + 1) − 1"):
            with self.subTest(marker=marker):
                claims = [part for line in lines if line.startswith("- ")
                          for part in line.split(". ") if marker in part]
                self.assertEqual(1, len(claims), marker)
                self.assertIn(key, claims[0].split("`")[1::2])

    def test_both_routes_and_saving_have_separate_labels_for_every_batch(self):
        key = "filter-candidates"
        page = (ROOT / self.entries[key].path).read_text(encoding="utf-8")
        table, = (block for block in page.split("\n\n") if block.startswith("| Calculation and guide |"))
        header, _, *rows = table.splitlines()
        self.assertIn("All ten pass", header)
        self.assertEqual(3, len(rows))
        for name, row in zip(("Direct", "Screen then verify", "Difference"), rows):
            label, *amounts = (part.strip() for part in row.strip("|").split("|"))
            self.assertTrue(label.startswith(name), label)
            self.assertIn(key, label.split("`")[1::2])
            self.assertEqual(3, len(amounts))
        for passed, column in zip((5, 6, 10), zip(*(row.strip("|").split("|")[1:] for row in rows))):
            direct, screened, difference = column
            cost = 20 + 10 * 2 + passed * 10
            self.assertEqual("100", direct.split()[0])
            self.assertEqual(str(cost), screened.split()[0])
            delta = str(100 - cost).replace("-", "−")
            self.assertIn(f"100 − {cost} = {delta}", difference.split("`")[1::2])

    def test_route_costs_stand_alone_in_rows_and_bullets(self):
        key = "filter-candidates"
        lines = (ROOT / self.entries[key].path).read_text(encoding="utf-8").splitlines()
        for prefix, formula in (("|", "nD"), ("|", "B + nF + sC"),
                                ("-", "10 × 10 = 100"), ("-", "20 + 10 × 2 + 10s")):
            with self.subTest(formula=formula):
                rows = [line for line in lines if line.startswith(prefix)
                        and formula in line.split("`")[1::2]]
                self.assertEqual(1, len(rows), formula)
                row = rows[0]
                label = row.split("|")[1] if prefix == "|" else row.split("`" + formula)[0]
                self.assertIn(key, label.split("`")[1::2])

    def test_each_cost_case_names_the_guide_in_its_own_label(self):
        cases = {
            "filter-path-suffixes": ("G + L + W", "2(G + L) + W", "G + 2L + W",
                                     "2^d(b + 1)", "min(m, 2^d)(b + 1)"),
            "prune-search": ("O(q(h + 1)w)", "O((min(c, u) + d + 1)w)",
                             "Θ(uw)", "O((u + d + 1)w)"),
            "search-penalties": ("0", "1", "0", "1 + ceil(log2 h)"),
        }
        for key, expected in cases.items():
            with self.subTest(guide=key):
                page = (ROOT / self.entries[key].path).read_text(encoding="utf-8")
                rows = [line.strip("|").split("|") for block in page.split("\n\n")
                        if block.startswith("| Case and guide |") for line in block.splitlines()[2:]]
                self.assertEqual(len(expected), len(rows))
                for cells, formula in zip(rows, expected):
                    self.assertIn(key, cells[0].split("`")[1::2])
                    self.assertIn(formula, "|".join(cells[1:]).split("`")[1::2])
                if key == "search-penalties":
                    self.assertIn("certified", rows[0][0])
                    self.assertIn("W = 1", rows[2][0])
                    self.assertIn("W > 1", rows[3][0])

    def test_rejected_alternatives_and_special_cases_label_the_claim_itself(self):
        examples = {
            "filter-path-suffixes": ("exponential time", "exponential space"),
            "prune-search": ("Θ((d + 1)w)", "Θ(2^d w)"),
        }
        for key, markers in examples.items():
            page = (ROOT / self.entries[key].path).read_text(encoding="utf-8")
            for marker in markers:
                with self.subTest(guide=key, claim=marker):
                    claims = [part for line in page.splitlines() if line.startswith("- ")
                              for part in re.split(r"(?<=[.!?])\s+", line) if marker in part]
                    self.assertEqual(1, len(claims))
                    self.assertIn(key, claims[0].split("`")[1::2])

    def test_adjacent_estimates_each_identify_the_guide(self):
        examples = {
            "filter-path-suffixes": (("Search", "2^d"), ("Memoization", "2^d"),
                                     ("Cache storage", "Θ(c(b + 1))"),
                                     ("Graph preparation", "once per version"),
                                     ("Version validation", "once per request")),
            "search-penalties": (("Early recovery", "one new pass"),
                                 ("Adjacent-price verification", "two new passes"),
                                 ("End-to-end work", "three passes"),
                                 ("End-to-end work", "four passes")),
        }
        for key, claims in examples.items():
            lines = (ROOT / self.entries[key].path).read_text(encoding="utf-8").splitlines()
            for operation, cost in claims:
                with self.subTest(guide=key, operation=operation, cost=cost):
                    sentences = [part for line in lines for part in line.split(". ")
                                 if part.startswith(operation + " ") and cost in part]
                    self.assertEqual(1, len(sentences), cost)
                    self.assertIn(key, sentences[0].split(cost)[0].split("`")[1::2])

    def test_recovery_cost_cites_its_own_guides(self):
        source = (ROOT / self.entries["search-penalties"].path).read_text(encoding="utf-8")
        rows = [line for line in source.splitlines() if line.startswith("| Fallback total")]
        self.assertEqual(1, len(rows))
        label, trigger, time, space = (cell.strip() for cell in rows[0].strip("|").split("|"))
        self.assertEqual({"search-penalties", "compare-costs"}, set(label.split("`")[1::2]))
        self.assertTrue(trigger and "+ E" in time and "max(S, M)" in space)
        estimates = [s for s in source.split(". ") if "max(S, M + B)" in s]
        self.assertEqual(1, len(estimates))
        self.assertIn("`compare-costs`", estimates[0])

    def assert_cost_rows(self, key, header, expected):
        page = (ROOT / self.entries[key].path).read_text(encoding="utf-8")
        tables = [block for block in page.split("\n\n") if block.startswith("| " + header + " |")]
        self.assertEqual(1, len(tables), header)
        rows = tables[0].splitlines()[2:]
        self.assertEqual(len(expected), len(rows))
        for row, (operation, expressions) in zip(rows, expected):
            with self.subTest(guide=key, operation=operation):
                label, cost, reason = (cell.strip() for cell in row.strip("|").split("|"))
                self.assertTrue(label.startswith(operation), label)
                self.assertIn(key, label.split("`")[1::2])
                self.assertTrue(reason)
                for expression in expressions:
                    self.assertIn(expression, cost.split("`")[1::2])

    def test_saved_passes_and_live_buffers_have_separate_labels(self):
        self.assert_cost_rows("search-penalties", "Pass accounting and guide", [
            ("All price calls", ["2 + q"]),
            ("Price stage", ["(2 + q)C", "S"]),
            ("Exact stage after release", ["M"]),
            ("Exact stage with retained scratch", ["M + B"]),
            ("Combined after release", ["(2 + q)C + E", "max(S, M)"]),
            ("Combined with retained scratch", ["(2 + q)C + E", "max(S, M + B)"]),
        ])

    def test_cache_frequency_and_unit_cost_are_explicit(self):
        self.assert_cost_rows("prune-search", "Lookup schedule and guide", [
            ("On every visit", ["z = q", "O(q(1 + hw))"]),
            ("Only at the start", ["z = 1", "O(1 + hw)"]),
            ("Only at selected nodes", ["0 ≤ z ≤ q", "O(z(1 + hw))"]),
            ("Retry without lookups", ["z = 0"]),
        ])

    def test_search_assumptions_and_lookup_limits_have_separate_labels(self):
        self.assert_cost_rows("prune-search", "Assumption and guide", [
            ("Insert or evict", ["O(1)", "O(w)"]),
            ("Visit without the journal", ["t", "t = Θ(1)"]),
            ("At most one insert per visit", ["u ≤ q"]),
            ("Inspect one record without eviction", ["h = 1", "Θ(uw)"]),
            ("Active frames", ["O((d + 1)w)"]),
        ])

    def test_tree_size_and_retry_peaks_have_separate_labels(self):
        self.assert_cost_rows("prune-search", "Traversal and guide", [
            ("Full tree", ["N(d) = (b^(d + 1) − 1) / (b − 1)"]),
            ("Single chain", ["N(d) = d + 1"]),
            ("Both attempts", ["v + N(d)"]),
            ("Release before retry", ["max(P, R)"]),
            ("Keep the journal", ["max(P, R + J)"]),
        ])

    def test_competing_means_and_margins_have_separate_labels(self):
        self.assert_cost_rows("compare-performance", "Comparison and guide", [
            ("Incumbent mean", ["10f + 10(1 − f) = 10"]),
            ("Candidate mean", ["5f + 15(1 − f) = 15 − 10f"]),
            ("Time difference", ["5 − 10f", "−2.5", "−25%"]),
            ("Irregular job", ["15 − 12 = +3", "+25%"]),
            ("Memory limit", ["72 − 64 = +8", "+12.5%"]),
        ])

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
