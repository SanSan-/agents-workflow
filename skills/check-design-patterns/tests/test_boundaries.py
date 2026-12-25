"""Minimal executable examples. No network, framework or database is required."""
import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from design import dependency_path


class Boundaries(unittest.TestCase):
    def test_separate_ownership(self):
        def eligible(age, rules):
            return age <= rules["cutoff"]

        def online(age, rules, authenticated):
            return authenticated and eligible(age, rules)

        rules = dict(cutoff=30)
        self.assertFalse(online(31, rules, True))
        rules["cutoff"] = 31
        self.assertTrue(eligible(31, rules))
        self.assertTrue(online(31, rules, True))
        self.assertFalse(online(31, rules, False))
        self.assertFalse(eligible(32, rules))

    def test_trim_abstractions(self):
        def import_gate(reader, close):
            try:
                return reader()
            finally:
                close()

        trace = []
        with self.assertRaises(ValueError):
            import_gate(lambda: int("invalid"), lambda: trace.append("close"))
        self.assertEqual(["close"], trace)

    def test_define_interfaces(self):
        def valid_store(write, read):
            try:
                write(8)
            except NotImplementedError:
                return False
            return read() >= 8

        def reject(version):
            raise NotImplementedError

        values = [7]
        self.assertFalse(valid_store(reject, lambda: 8))
        self.assertFalse(valid_store(values.append, lambda: values[0]))
        self.assertTrue(valid_store(values.append, lambda: values[-1]))

    def test_check_dependencies(self):
        base = [("app", "core"), ("app", "store"), ("store", "core")]
        self.assertEqual([], dependency_path("core", "store", base))
        via = base + [("core", "bridge"), ("bridge", "store")]
        self.assertEqual(["core","bridge","store"], dependency_path("core","store",via))
        self.assertEqual(["core","store"], dependency_path("core","store",via+[("core","store")]))
        self.assertEqual(["core","bridge","store","core"], dependency_path("core","core",via))

    def test_all_three_node_graphs(self):
        pairs = list(itertools.product(range(3), repeat=2))
        for mask in range(1 << len(pairs)):
            edges = {edge for i,edge in enumerate(pairs) if mask & (1 << i)}
            for start, end in pairs:
                path = dependency_path(start, end, edges)
                frontier = {start}
                for length in range(1, 4):
                    frontier = {v for u,v in edges if u in frontier}
                    if end in frontier:
                        self.assertEqual(length+1, len(path))
                        self.assertEqual((start, end), (path[0], path[-1]))
                        self.assertTrue(set(zip(path, path[1:])) <= edges)
                        break
                else:
                    self.assertFalse(path)
