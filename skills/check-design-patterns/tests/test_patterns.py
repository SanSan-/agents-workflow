"""Small contract checks for design alternatives."""
import unittest
from contextlib import ExitStack
from decimal import Decimal, ROUND_HALF_UP


class Patterns(unittest.TestCase):
    def test_choose_policies(self):
        def quote(valid, amount, policy):
            if not valid:
                raise ValueError
            return policy(Decimal(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        self.assertEqual(Decimal("1.01"), quote(True, "1.005", lambda rate: rate))
        self.assertEqual(Decimal("2.01"), quote(True, "1.005", lambda rate: rate * 2))
        with self.assertRaises(ValueError):
            quote(False, "1.005", lambda rate: self.fail("Unexpected calculation"))

    def test_model_transitions(self):
        def step(state, token, action):
            if state != ("held", token) or action not in ("pay", "cancel"):
                return state
            return ("sold", token) if action == "pay" else ("free", None)

        state = ("held", 2)
        self.assertEqual(state, step(state, 1, "pay"))
        self.assertEqual(state, step(state, 2, "unknown"))
        self.assertEqual(("sold", 2), step(state, 2, "pay"))
        self.assertEqual(("free", None), step(state, 2, "cancel"))
        for first, last in (("cancel", "pay"), ("pay", "cancel")):
            winner = step(state, 2, first)
            self.assertNotEqual(state, winner)
            self.assertEqual(winner, step(winner, 2, last))
            self.assertEqual(winner, step(winner, 2, first))

    def test_adapt_providers(self):
        def decode(source, code, missing=False):
            if code == 404:
                return "absent" if source == "A" else "access"
            if code != 200:
                return "unavailable"
            return "absent" if missing else "found"

        self.assertEqual("absent", decode("A", 404))
        self.assertEqual("access", decode("B", 404))
        self.assertEqual("absent", decode("B", 200, True))
        self.assertEqual("unavailable", decode("A", 500, True))

    def test_construct_resources(self):
        trace = []
        with ExitStack() as app:
            app.callback(trace.append, "transport")
            with self.assertRaises(OSError), ExitStack() as job:
                job.callback(trace.append, "token")
                job.callback(trace.append, "response")
                raise OSError
            self.assertEqual(["response", "token"], trace)
        self.assertEqual(["response", "token", "transport"], trace)

    def test_compose_wrappers(self):
        def run(allowed, hit, outcomes):
            trace = []
            try:
                trace.append("auth")
                if not allowed:
                    return trace
                trace.append("cache")
                if not hit:
                    for outcome in outcomes:
                        trace.append("timer")
                        if outcome != "transient":
                            break
                return trace
            finally:
                trace.append("audit")

        self.assertEqual(["auth","audit"], run(False,True,[]))
        self.assertEqual(["auth","cache","audit"], run(True,True,[]))
        self.assertEqual(["auth","cache","timer","timer","audit"], run(True,False,["transient","ok"]))
        self.assertEqual(["auth","cache","timer","audit"], run(True,False,["permanent","ok"]))
