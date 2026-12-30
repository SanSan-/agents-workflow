import unittest
from collections import defaultdict, deque
from statistics import median
from threading import Event, Lock, Thread


class CountingSource:
    def __init__(self, rows):
        self.rows = rows
        self.calls = []
        self.owner = 3

    def read(self, scope, keys):
        self.calls.append(("read", scope, tuple(keys)))
        return {k: self.rows[scope, k] for k in keys if (scope, k) in self.rows}

    def check(self, owner):
        self.calls.append(("check", owner))
        return self.owner == owner


def load(source, requests, capacity):
    source.calls.append(("setup",))
    grouped = defaultdict(dict)
    for scope, key in requests:
        grouped[scope][key] = None
    cache = {}
    for scope, unique in grouped.items():
        keys = list(unique)
        for offset in range(0, len(keys), capacity):
            page = source.read(scope, keys[offset:offset + capacity])
            cache.update(((scope, key), value) for key, value in page.items())
    return [cache.get(request) for request in requests]


class ExternalCallTests(unittest.TestCase):
    def test_groups_and_hidden_listener(self):
        requests = [(scope, k) for scope, count in (("a", 5), ("b", 3)) for k in range(count)]
        source = CountingSource({key: str(key) for key in requests})
        res = load(source, requests, 4)
        self.assertEqual([source.rows[key] for key in requests], res)
        self.assertTrue(source.check(3))
        source.owner = 4
        self.assertFalse(source.check(3))
        self.assertEqual(6, len(source.calls))
        for scope, key in requests:
            source.read(scope, [key])
        self.assertEqual(14, len(source.calls))

    def test_empty_exact_duplicate_missing_and_scope(self):
        source = CountingSource({("a", 1): 4, ("b", 1): 8})
        self.assertEqual([], load(source, [], 2))
        self.assertEqual([("setup",)], source.calls)
        source.calls.clear()
        requests = [("a", 1), ("a", 2), ("b", 1), ("a", 1)]
        self.assertEqual([4, None, 8, 4], load(source, requests, 2))
        self.assertEqual([("setup",), ("read", "a", (1, 2)), ("read", "b", (1,))], source.calls)

    def test_retry_counts_every_attempt(self):
        class RetrySource(CountingSource):
            def attempt(self, scope, keys):
                page = super().read(scope, keys)
                if len(self.calls) == 2:
                    raise TimeoutError
                return page

            def read(self, scope, keys):
                try:
                    return self.attempt(scope, keys)
                except TimeoutError:
                    return self.attempt(scope, keys)

        source = RetrySource({("a", k): k for k in range(5)})
        self.assertEqual(list(range(5)), load(source, list(source.rows), 4))
        self.assertEqual(4, len(source.calls))


class Log:
    def __init__(self, entries, limit):
        self.entries = entries
        self.limit = limit
        self.live = 0
        self.records = deque()
        self.seq = 0
        self.connections = {}
        self.terminal = None

    def publish(self, text, terminal=False):
        data = text.encode("utf-8")
        if len(data) > self.limit:
            raise ValueError("oversize")
        while self.live + len(data) > self.limit or len(self.records) == self.entries:
            self.live -= len(self.records.popleft()[1])
        self.seq += 1
        self.records.append((self.seq, data))
        self.live += len(data)
        if terminal:
            self.terminal = self.records[-1]

    def resume(self, ack):
        if self.records and ack < self.records[0][0] - 1:
            raise LookupError("gap")
        return [item for item in self.records if item[0] > ack]

    def detach(self, user, generation):
        if self.connections.get(user) == generation:
            del self.connections[user]


class BroadcastTests(unittest.TestCase):
    def test_gap_for_one_of_two_readers(self):
        log = Log(2, 20)
        log.connections.update(fast=1, slow=1)
        log.publish("a")
        ack = log.resume(0)[0][0]
        log.publish("b")
        log.publish("c")
        self.assertEqual([(2, b"b"), (3, b"c")], log.resume(ack))
        with self.assertRaises(LookupError):
            log.resume(0)

    def test_terminal_without_reader_and_reconnect(self):
        log = Log(5, 4)
        log.publish("a")
        log.publish("éé")
        self.assertEqual([(2, "éé".encode("utf-8"))], log.resume(1))
        with self.assertRaises(ValueError):
            log.publish("ééé", terminal=True)
        self.assertEqual(2, log.seq)
        log.publish("done", terminal=True)
        log.connections["client"] = 2
        log.detach("client", 1)
        self.assertEqual(2, log.connections["client"])
        self.assertEqual((3, b"done"), log.terminal)
        self.assertEqual(4, log.live)


class Job:
    def __init__(self):
        self.lock = Lock()
        self.state = "pending"
        self.releases = 0
        self.stop = Event()
        self.error = None

    def settle(self, expected, error=None):
        with self.lock:
            if self.state != expected:
                return
            self.error = error
            self.state = "settled"
            self.releases += 1

    def cancel(self):
        self.stop.set()
        self.settle("pending")

    def run(self, action):
        with self.lock:
            if self.state != "pending":
                return
            self.state = "running"
        try:
            action()
        except BaseException as exc:
            self.settle("running", exc)
            raise
        self.settle("running")


class CompletionTests(unittest.TestCase):
    def test_cancel_running_writer(self):
        job = Job()
        started = Event()
        resume = Event()

        def writer():
            started.set()
            if not resume.wait(10):
                raise TimeoutError

        worker = Thread(target=job.run, args=(writer,))
        worker.start()
        try:
            self.assertTrue(started.wait(5))
            job.cancel()
            job.cancel()
            self.assertTrue(job.stop.is_set())
            self.assertEqual(0, job.releases)
        finally:
            resume.set()
            worker.join(5)
        self.assertFalse(worker.is_alive())
        self.assertIsNone(job.error)
        self.assertEqual(1, job.releases)

    def test_cancel_before_start_and_rejection(self):
        for failure in (None, RuntimeError("rejected")):
            job = Job()
            job.settle("pending", failure)
            job.cancel()
            job.run(self.fail)
            self.assertIs(failure, job.error)
            self.assertEqual(1, job.releases)

    def test_inline_failure_then_submission_failure(self):
        job = Job()
        original = ValueError("command failed")

        def fail():
            raise original

        with self.assertRaises(ValueError):
            job.run(fail)
        job.settle("pending", RuntimeError("submission"))
        self.assertIs(original, job.error)
        self.assertEqual(1, job.releases)


class ComparisonTests(unittest.TestCase):
    def test_record_and_paired_runs_can_disagree(self):
        baseline = [102, 103, 101, 102, 102]
        candidate = [99, 108, 107, 110, 108]
        self.assertEqual(-2, min(candidate) - min(baseline))
        self.assertEqual(6, median(candidate) - median(baseline))
        self.assertEqual(4, sum(new > old for old, new in zip(baseline, candidate)))

    def test_charge_shared_setup_once_and_each_retry_separately(self):
        def run(retries):
            total = 0
            ready = False
            for job in range(100):
                total += 2
                if job >= retries:
                    continue
                if not ready:
                    total += 20
                    ready = True
                total += 80
            return total

        self.assertEqual(200, run(0))
        self.assertEqual(940, run(9))
        self.assertEqual(1020, run(10))
        self.assertLess(run(9), 100 * 10)
        self.assertGreater(run(10), 100 * 10)

    def test_mix_reverses_a_win(self):
        def mean(flat, irregular):
            return (5 * flat + 15 * irregular) / (flat + irregular)

        self.assertLess(mean(3, 1), 10)
        self.assertEqual(10, mean(2, 2))
        self.assertGreater(mean(1, 3), 10)
        self.assertEqual(80, 100 - 40 + 40 / 2)


class ResourceDiagnosisTests(unittest.TestCase):
    @staticmethod
    def observe(attempts):
        requests = set()
        success = set()
        failures = defaultdict(int)
        for key, outcome in attempts:
            requests.add(key)
            if outcome == "ok":
                success.add(key)
            else:
                failures[outcome] += 1
        retries = len(attempts) - len(requests)
        per_completion = len(attempts) / len(success) if success else None
        return len(requests), len(success), failures, retries, per_completion

    def test_retries_hidden_by_successful_completions(self):
        normal = [(key, "ok") for key in range(100)]
        slow = [(key, "timeout") for key in range(10)] + normal

        self.assertEqual((100, 100, {}, 0, 1.0), self.observe(normal))
        self.assertEqual((100, 100, {"timeout": 10}, 10, 1.1), self.observe(slow))

    def test_failure_without_retry_or_completion(self):
        attempts = [(1, "rejected"), (2, "timeout")]

        self.assertEqual((2, 0, {"rejected": 1, "timeout": 1}, 0, None),
                         self.observe(attempts))

    def test_pool_ceiling_occupancy_and_burst_requirement(self):
        budget, replicas = 34, 5
        ceiling = budget // replicas
        arrivals = [0] * 4 + [50] * 4
        period, hold = 100, 20
        occupancy = len(arrivals) * hold / period

        def qualifies(limit):
            free = [0] * limit
            for arrival in arrivals:
                index = free.index(min(free))
                start = max(arrival, free[index])
                if start - arrival > 10:
                    return False
                free[index] = start + hold
            return max(free) <= period

        working = next((n for n in range(1, ceiling + 1) if qualifies(n)), None)

        self.assertEqual((6, 1.6, 4), (ceiling, occupancy, working))
        self.assertLessEqual(ceiling * replicas, budget)
        self.assertGreater((ceiling + 1) * replicas, budget)
        self.assertTrue(qualifies(ceiling))
