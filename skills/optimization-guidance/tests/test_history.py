import unittest
from collections import OrderedDict
from fractions import Fraction


class Series:
    def __init__(self, width):
        self.width = width
        self.records = []
        self.sums = []
        self.steps = 0

    def apply(self, pos, revision, value, confirmed):
        size = len(self.records)
        if pos < 0 or pos > size:
            raise ValueError("gap")
        record = (revision, value, confirmed)
        if pos == size:
            if pos and not self.records[-1][2]:
                raise ValueError("open tail")
            self.records.append(record)
            self.sums.append(0)
        else:
            old, previous, final = self.records[pos]
            if revision < old or record == self.records[pos]:
                return
            if revision == old and previous != value:
                raise ValueError("conflicting payload")
            if final and not confirmed:
                raise ValueError("cannot reopen")
            self.records[pos] = record
        for i in range(pos, min(len(self.records), pos + self.width)):
            before = self.sums[i - 1] if i else 0
            eviction = self.records[i - self.width][1] if i >= self.width else 0
            self.sums[i] = before + self.records[i][1] - eviction
            self.steps += 1


def group_ranges(windows):
    groups = []
    for start, stop in sorted(windows):
        if start > stop:
            raise ValueError("reversed interval")
        if start == stop:
            continue
        if groups and start <= groups[-1][1]:
            groups[-1][1] = max(groups[-1][1], stop)
        else:
            groups.append([start, stop])
    return groups


def deliver(windows, read):
    boundaries = []
    for consumer, (start, stop) in enumerate(windows):
        if start < stop:
            boundaries.extend(((start, True, consumer), (stop, False, consumer)))
    boundaries.sort()
    active = OrderedDict()
    cursor = 0
    outputs = [[] for _ in windows]
    for start, stop in group_ranges(windows):
        for event in read(start, stop):
            while cursor < len(boundaries) and boundaries[cursor][0] <= event[0]:
                _, entering, key = boundaries[cursor]
                if entering:
                    active[key] = None
                else:
                    del active[key]
                cursor += 1
            for key in active:
                outputs[key].append(event)
    return outputs


class Pages:
    def __init__(self, capacity):
        self.capacity = capacity
        self.closed = []
        self.tail = []
        self.copied = 0

    def append(self, value):
        self.tail.append(value)
        if len(self.tail) == self.capacity:
            self.closed.append(tuple(self.tail))
            self.copied += len(self.tail)
            self.tail.clear()

    def snapshot(self):
        self.copied += len(self.tail)
        return self.closed, len(self.closed), tuple(self.tail)

    def correct(self, pos, value):
        page, offset = divmod(pos, self.capacity)
        if page == len(self.closed):
            self.tail[offset] = value
            return
        self.closed = self.closed.copy()
        old = self.closed[page]
        self.closed[page] = old[:offset] + (value,) + old[offset + 1:]


def materialize(view):
    pages, limit, tail = view
    return [x for page in pages[:limit] for x in page] + list(tail)


def compress(events):
    runs = []
    for event in events:
        if event[0] == "idle" and runs and runs[-1][0] == event:
            runs[-1][1] += 1
        else:
            runs.append([event, 1])
    return runs


class SeriesTests(unittest.TestCase):
    def check_reference(self, series):
        values = [item[1] for item in series.records]
        expected = [sum(values[max(0, end - series.width):end]) for end in range(1, len(values) + 1)]
        self.assertEqual(expected, series.sums)

    def test_replace_confirm_append_and_late_repair(self):
        stream = Series(3)
        arrivals = [(0, 1, 2, True), (1, 1, 5, True), (2, 1, 7, False),
                    (2, 2, 9, False), (2, 2, 9, False), (2, 1, 7, False),
                    (2, 2, 9, True), (3, 1, 4, True), (0, 2, 19, True)]
        expected = [2, 7, 14, 16, 16, 16, 16, 18, 18]
        for arrival, total in zip(arrivals, expected):
            stream.apply(*arrival)
            self.check_reference(stream)
            self.assertEqual(total, stream.sums[-1])
        self.assertEqual(9, stream.steps)

    def test_gap_conflict_and_open_tail_are_atomic(self):
        stream = Series(1)
        stream.apply(0, 1, 12, False)
        for arrival in [(2, 1, 17, True), (0, 1, 13, False), (1, 1, 17, True)]:
            with self.assertRaises(ValueError):
                stream.apply(*arrival)
            self.assertEqual([(1, 12, False)], stream.records)
            self.assertEqual(1, stream.steps)

    def test_interleaved_keys_and_new_configuration(self):
        series = {("A", 1): Series(1), ("B", 1): Series(1), ("A", 2): Series(2)}
        for pos, number in enumerate((3, 5, 6)):
            for (key, width), stream in series.items():
                stream.apply(pos, 1, number if key == "A" else 2, True)
                self.check_reference(stream)
        self.assertEqual([6, 2, 11], [s.sums[-1] for s in series.values()])

    def test_large_offset_loses_variance(self):
        offset = float(1 << 30)
        values = (offset - 1, offset + 1)
        mean = sum(values) / len(values)
        raw = sum(x * x for x in values) / len(values) - mean * mean
        centered = sum((x - mean) ** 2 for x in values) / len(values)
        self.assertEqual(0, raw)
        self.assertEqual(1, centered)

    def test_revise_preview_from_committed_state(self):
        def step(prev, value):
            return Fraction(prev + value, 2)
        previews = [step(10, value) for value in [14, 18, 18]]
        self.assertEqual([12, 14, 14], previews)
        self.assertEqual(15, step(previews[0], 18))
        self.assertEqual(13, step(previews[-1], 12))


class SharingTests(unittest.TestCase):
    def test_exact_delivery_and_read_count(self):
        windows = [(2, 6), (4, 8), (10, 11)]
        reads = []

        def read(start, stop):
            reads.extend(range(start, stop))
            return [(i,) for i in range(start, stop)]

        output = deliver(windows, read)
        self.assertEqual([2, 3, 4, 5, 6, 7, 10], reads)
        self.assertEqual(9, sum(map(len, output)))
        self.assertEqual([[(i,) for i in range(start, stop)] for start, stop in windows], output)

    def test_sparse_equal_times_empty_and_touching_ranges(self):
        windows = [(3, 7), (5, 5), (2, 5), (2, 10), (10, 12), (18, 19), (3, 7)]
        events = [(2, 1), (4, 2), (4, 3), (7, 4), (10, 5), (19, 6)]

        def read(start, stop):
            return [event for event in events if start <= event[0] < stop]

        self.assertEqual([read(*span) for span in windows], deliver(windows, read))
        self.assertEqual([[2, 12], [18, 19]], group_ranges(windows))
        self.assertEqual([], group_ranges([]))

    def test_old_snapshots_expose_only_their_original_prefix(self):
        log = Pages(4)
        views = []
        for value in range(63):
            log.append(value)
            views.append(log.snapshot())
        self.assertLessEqual(log.copied, 63 + 3 * len(views))
        log.correct(1, -1)
        log.correct(62, -2)
        for n, view in enumerate(views, 1):
            self.assertEqual(list(range(n)), materialize(view))
        changed = materialize(log.snapshot())
        self.assertEqual((-1, -2), (changed[1], changed[-1]))

    def test_action_breaks_a_passive_run(self):
        idle, action = ("idle", 1), ("command", 1)
        events = [idle, idle, action, action, idle, ("idle", 2)]
        runs = compress(events)
        self.assertEqual([2, 1, 1, 1, 1], [n for _, n in runs])
        self.assertEqual(events, [event for event, n in runs for _ in range(n)])

def update_buffer(buffer, identity, patch_base, values, changed):
    if identity != patch_base or len(buffer) != len(values):
        buffer[:] = values
        return len(values)
    for i in range(changed, len(values)):
        buffer[i] = values[i]
    return len(values) - changed


class TailTests(unittest.TestCase):
    def test_copy_only_the_proven_suffix(self):
        identity = ("A", 3, 0, 5)
        for base, values, expected in [
            (identity, [2, 5, 9], 1),
            (("A", 3, 0, 4), [3, 5, 9], 3),
            (("A", 3, 1, 5), [5, 7, 9], 3),
            (("A", 4, 0, 5), [3, 5, 9], 3),
            (("B", 3, 0, 5), [3, 5, 9], 3),
            (identity, [2, 5, 7, 9], 4),
        ]:
            buffer = [2, 5, 7]
            self.assertEqual(expected, update_buffer(buffer, identity, base, values, 2))
            self.assertEqual(values, buffer)
