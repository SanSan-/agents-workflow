"""Versioned routing, coverage and issue history fixtures."""
import unittest


class Review(unittest.TestCase):
    def test_migrate_safely(self):
        routes = {}
        sent = []
        for order, current in [(1,"old"), (1,"new"), (2,"new"), (2,"old"), (3,"old")]:
            if order not in routes:
                routes[order] = current
                sent.append((order,current))
        self.assertEqual([(1,"old"), (2,"new"), (3,"old")], sent)

    def test_audit_scope(self):
        def assess(imports):
            if imports is None:
                return "unverified"
            return "violation" if any(p.startswith("lib.private.") for p in imports) else "clear"

        self.assertEqual("violation", assess(["lib.private.Type"]))
        self.assertEqual("clear", assess(["lib.privateers.Type"]))
        self.assertEqual("unverified", assess(None))

    def test_track_findings(self):
        status = {"one": "open", "two": "open", "three": "closed"}
        evidence = {"one":[8], "two":[2], "three":[5]}
        for _ in range(2):
            for key, line in [("one",51), ("three",6)]:
                if evidence[key][-1] != line:
                    evidence[key].append(line)
                if status[key] == "closed":
                    status[key] = "reopened"
        self.assertEqual({"one":"open", "two":"open", "three":"reopened"}, status)
        self.assertEqual({"one":[8,51], "two":[2], "three":[5,6]}, evidence)

    def test_enforce_boundaries(self):
        def check(approved, current, complete):
            if not complete:
                raise ValueError("Incomplete scan")
            return current - approved, approved & current

        allowed = {"m.a","m.b","m.c"}
        replacement, _ = check(allowed, {"m.a","m.b","m.d"}, True)
        self.assertEqual({"m.d"}, replacement)
        new, reduced = check(allowed, {"m.a","m.b"}, True)
        self.assertFalse(new)
        self.assertEqual({"m.c"}, check(reduced, allowed, True)[0])
        with self.assertRaises(ValueError):
            check(allowed, set(), False)
