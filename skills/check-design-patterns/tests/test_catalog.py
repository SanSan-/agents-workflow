"""Exercise the public CLI and match every guide to an operation."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import design


QUERIES = {
    "separate-ownership": "shared business rules",
    "trim-abstractions": "unnecessary layer",
    "define-interfaces": "weaker guarantees",
    "check-dependencies": "indirect imports",
    "choose-policies": "tariff strategy",
    "model-transitions": "state machine",
    "adapt-providers": "translate errors",
    "construct-resources": "partial initialization",
    "compose-wrappers": "audit per request",
    "publish-events": "slow consumer",
    "settle-work": "inline execution",
    "retry-effects": "lost acknowledgement",
    "deliver-changes": "broker database commit",
    "place-reads": "lazy load",
    "migrate-safely": "shadow mode",
    "audit-scope": "review package",
    "track-findings": "repeated audit",
    "enforce-boundaries": "freeze baseline",
}


class Catalog(unittest.TestCase):
    def test_coverage(self):
        catalog = design.read_catalog()
        files = {p.relative_to(ROOT).as_posix() for p in (ROOT / "guides").rglob("*.md")}
        self.assertEqual(files, {g.path for g in catalog.values()})
        self.assertEqual(set(catalog), set(QUERIES))
        for key, query in QUERIES.items():
            with self.subTest(query=query):
                self.assertIn(key, [g.id for g in design.search(catalog, query)[:2]])
                self.assertEqual(key, design.search(catalog, key)[0].id)
        self.assertEqual([], design.search(catalog, "median integer array"))

    def test_retry_search(self):
        catalog = design.read_catalog()
        for query in ("restart", "competing claims", "concurrent redelivery", "lease expiry", "retry owner"):
            with self.subTest(query=query):
                self.assertEqual("retry-effects", design.search(catalog, query)[0].id)

    def test_links(self):
        for file in ROOT.rglob("*.md"):
            text = file.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"[\u0400-\u04ff\ufeff]")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith("https://"):
                    continue
                self.assertTrue((file.parent / link.split("#")[0]).is_file(), (file, link))

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", "-X", "utf8", str(design.ROOT / "scripts/design.py"),
                               *args], capture_output=True, encoding="utf-8", check=False)

    def test_public_commands(self):
        self.assertEqual(4, len(json.loads(self.cli("list", "--categories").stdout)))
        self.assertEqual(4, len(json.loads(self.cli("list", "-c", "review").stdout)))
        self.assertEqual("retry-effects", json.loads(self.cli("search", "retry timeout").stdout)[0]["id"])
        keys = ("settle-work", "audit-scope")
        actual = self.cli("retrieve", ",".join(keys + keys)).stdout.strip()
        catalog = design.read_catalog()
        expected = "\n\n".join((ROOT / catalog[k].path).read_text(encoding="utf-8").strip() for k in keys)
        self.assertEqual(expected, actual)
        for args in [("retrieve", "audit-scope,../SKILL.md"), ("list", "-c", "unknown"),
                     ("path", "a", "b", "a:")]:
            res = self.cli(*args)
            self.assertNotEqual(0, res.returncode)
            self.assertEqual("", res.stdout)
        res = self.cli("path", "a", "c", "a:b", "b:c")
        self.assertEqual(["a", "b", "c"], json.loads(res.stdout)["path"])
