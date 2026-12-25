"""Deterministic event schedules for the delivery and ownership examples."""
from collections import defaultdict
from contextlib import closing
from itertools import permutations
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest


class RetryClaims(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory(prefix="retry-effects-")
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "requests.db"
        with closing(sqlite3.connect(path, isolation_level=None)) as db:
            db.execute("CREATE TABLE requests (id TEXT PRIMARY KEY, intent TEXT, state TEXT, "
                       "generation INTEGER, remaining INTEGER, cutoff INTEGER)")
            db.execute("INSERT INTO requests VALUES ('A/7', 'file1', 'ready', 4, 1, 30)")
        self.workers = {}
        for name in ("client", "recovery"):
            db = sqlite3.connect(path, isolation_level=None)
            self.addCleanup(db.close)
            self.workers[name] = db

    @staticmethod
    def read(db):
        return db.execute("SELECT state, generation, remaining FROM requests WHERE id = 'A/7'").fetchone()

    @staticmethod
    def claim(db, generation, intent="file1", arrival=20):
        return db.execute(
            "UPDATE requests SET state = 'sending', generation = generation + 1, remaining = remaining - 1 "
            "WHERE id = 'A/7' AND intent = ? AND state = 'ready' AND generation = ? "
            "AND remaining > 0 AND ? < cutoff", (intent, generation, arrival)
        ).rowcount

    def test_only_winner_sends_after_restart(self):
        for first, second in permutations(self.workers):
            with self.subTest(first=first):
                a, b = self.workers[first], self.workers[second]
                a.execute("UPDATE requests SET state = 'ready', generation = 4, remaining = 1")
                snapshots = [self.read(a), self.read(b)]
                self.assertEqual([("ready", 4, 1)] * 2, snapshots)
                sent = [name for name, (_, generation, _) in zip((first, second), snapshots)
                        if self.claim(self.workers[name], generation)]
                self.assertEqual([first], sent)
                self.assertEqual(("sending", 5, 0), self.read(b))

    def test_unique_record_alone_allows_two_senders(self):
        candidates = [db for db in self.workers.values() if self.read(db)[0] == "ready"]
        sent = sum(db.execute("UPDATE requests SET state = 'sending' WHERE id = 'A/7'").rowcount
                   for db in candidates)
        self.assertEqual(2, sent)

    def test_expired_or_changed_request_cannot_consume_budget(self):
        a, b = self.workers.values()
        self.assertEqual(0, self.claim(a, 4, intent="file2"))
        self.assertEqual(0, self.claim(b, 4, arrival=30))
        self.assertEqual(("ready", 4, 1), self.read(a))
        self.assertEqual(1, self.claim(b, 4, arrival=29))
        b.execute("UPDATE requests SET state = 'ready'")
        self.assertEqual(0, self.claim(a, 5, arrival=29))
        self.assertEqual(("ready", 5, 0), self.read(a))

    def test_old_owner_cannot_complete_new_attempt(self):
        a, b = self.workers.values()
        self.assertEqual(1, self.claim(b, 4))
        finish = "UPDATE requests SET state = 'done' WHERE id = 'A/7' AND generation = ? AND state = 'sending'"
        self.assertEqual(0, a.execute(finish, (4,)).rowcount)
        self.assertEqual(("sending", 5, 0), self.read(a))
        self.assertEqual(1, b.execute(finish, (5,)).rowcount)
        self.assertEqual(("done", 5, 0), self.read(a))


class Systems(unittest.TestCase):
    def test_publish_events(self):
        history, latest, cursor = [], 0, 0
        for version in [1, 3, 1, 2, 3]:
            latest = max(latest, version)
            if version == cursor + 1:
                history.append(version)
                cursor = version
        self.assertEqual([1, 2, 3], history)
        self.assertEqual(3, latest)

    def test_settle_work(self):
        for order in permutations(("start", "cancel", "finish", "reject")):
            if order.index("finish") < order.index("start"):
                continue
            state, releases = "pending", 0
            for event in order:
                if event == "start" and state == "pending":
                    state = "running"
                elif ((state == "pending" and event in ("reject","cancel")) or
                      (state == "running" and event == "finish")):
                    state = "settled"
                    releases += 1
                if state == "running":
                    self.assertEqual(0, releases)
            self.assertEqual(("settled", 1), (state, releases))

    def test_retry_effects(self):
        effects, status = [], "new"
        for event in ["send", "timeout", "empty_read", "send", "found", "send"]:
            if event == "send" and status == "new":
                status = "pending"
                effects.append("print")
            if event == "timeout":
                status = "unknown"
            if event == "found":
                status = "done"
        self.assertEqual(["print"], effects)
        self.assertEqual("done", status)

    def test_deliver_changes(self):
        for rollback in [False, True]:
            pending = [] if rollback else ["e1"]
            delivered = pending + pending
            processed, stock = set(), 2
            for event in delivered:
                if event not in processed:
                    stock, processed = stock-1, processed | {event}
            self.assertEqual(2 if rollback else 1, stock)

    def test_place_reads(self):
        rows = [("X", k) for k in (1,2,3,1,4,5,6)] + [("Y", k) for k in (1,2,1)]
        groups = defaultdict(set)
        for scope, key in rows:
            groups[scope].add(key)
        requests, index = 1, {}
        for scope, keys in groups.items():
            ids = sorted(keys)
            for start in range(0, len(ids), 4):
                requests += 1
                index.update({(scope,k): scope+str(k) for k in ids[start:start+4]})
        self.assertEqual(4, requests)
        self.assertEqual([s+str(k) for s,k in rows], [index[row] for row in rows])
