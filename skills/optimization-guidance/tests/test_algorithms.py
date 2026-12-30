import itertools
import operator
import unittest
from fractions import Fraction
from functools import reduce


class ReadCounter:
    def __init__(self, values):
        self.values = values
        self.reads = 0

    def __len__(self):
        return len(self.values)

    def __getitem__(self, index):
        self.reads += 1
        return self.values[index]


def count_odd_windows(values, target):
    if target < 0:
        return 0
    left = odds = choices = total = 0
    for right in range(len(values)):
        odd = values[right] & 1
        if target == 0:
            choices = 0 if odd else choices + 1
        else:
            if odd:
                odds += 1
                choices = 0
            while odds == target:
                choices += 1
                odds -= values[left] & 1
                left += 1
        total += choices
    return total


def write_tokens(chunks, emit):
    started = False
    for chunk in chunks:
        for token in chunk:
            if token:
                if started:
                    emit(" ")
                emit(token)
                started = True


class RangeSum:
    def __init__(self, size):
        self.delta = [0] * (size + 1)
        self.weighted = [0] * (size + 1)
        self.visits = 0

    def _change(self, pos, amount):
        i = pos + 1
        weight = amount * pos
        while i < len(self.delta):
            self.visits += 1
            self.delta[i] += amount
            self.weighted[i] += weight
            i += i & -i

    def add(self, left, right, amount):
        self._change(left, amount)
        self._change(right + 1, -amount)

    def prefix(self, pos):
        i = pos + 1
        total = 0
        while i:
            self.visits += 1
            total += (pos + 1) * self.delta[i] - self.weighted[i]
            i -= i & -i
        return total


def distinct_squares(values):
    last = {}
    index = RangeSum(len(values))
    current = total = 0
    for right, value in enumerate(values):
        left = last.get(value, 0)
        old = index.prefix(right) - index.prefix(left - 1)
        current += (old << 1) + right - left + 1
        index.add(left, right, 1)
        last[value] = right + 1
        total += current
    return total, index.visits


def build_disjoint(values, combine):
    n = len(values)
    levels = []
    half = 1
    while half < n:
        layer = list(values)
        for start in range(0, n, half << 1):
            middle = min(n, start + half)
            for i in range(middle - 2, start - 1, -1):
                layer[i] = combine(values[i], layer[i + 1])
            for i in range(middle + 1, min(n, middle + half)):
                layer[i] = combine(layer[i - 1], values[i])
        levels.append(layer)
        half <<= 1

    def query(left, right):
        if left == right:
            return values[left]
        layer = levels[(left ^ right).bit_length() - 1]
        return combine(layer[left], layer[right])
    return query


def subarrays(values):
    return (values[i:j] for i in range(len(values)) for j in range(i + 1, len(values) + 1))


def passes_gate(height):
    return (height - 10) * 386 <= 104 * (750 - 593)


class ScanTests(unittest.TestCase):
    def test_every_short_parity_sequence(self):
        for n in range(9):
            for values in itertools.product((2, -3), repeat=n):
                counts = [sum(x & 1 for x in part) for part in subarrays(values)]
                for target in range(-1, n + 2):
                    self.assertEqual(counts.count(target), count_odd_windows(values, target))

    def test_even_plateau_work(self):
        for m in (2, 64, 65536):
            values = ReadCounter([2] * m + [1] + [2] * m)
            self.assertEqual((m + 1) ** 2, count_odd_windows(values, 1))
            self.assertLessEqual(values.reads, len(values) << 1)

    def test_streamed_tokens(self):
        chunks = [[], ["", "α"], [], ["β", "", "γ"], [""]]
        parts = []
        write_tokens(chunks, parts.append)
        self.assertEqual(["α", " ", "β", " ", "γ"], parts)
        self.assertEqual("α β γ", "".join(parts))


class RangeTests(unittest.TestCase):
    def test_all_short_distinct_totals(self):
        for n in range(8):
            for values in itertools.product(range(3), repeat=n):
                expected = sum(len(set(part)) ** 2 for part in subarrays(values))
                total, visits = distinct_squares(values)
                self.assertEqual(expected, total, values)
                self.assertLessEqual(visits, 4 * n * n.bit_length())

    def test_high_distinct_count(self):
        n = 100000
        total, visits = distinct_squares(range(n))
        self.assertEqual(n * (n + 1) ** 2 * (n + 2) // 12, total)
        self.assertLessEqual(visits, 4 * n * n.bit_length())

    def test_first_last_and_negative_boundary(self):
        index = RangeSum(5)
        for args in ((0, 4, 3), (1, 3, -2), (4, 4, 5)):
            index.add(*args)
        self.assertEqual([0, 3, 4, 5, 6, 14], [index.prefix(i) for i in range(-1, 5)])

    def test_non_idempotent_and_ordered_operations(self):
        data = [(operator.mul, [2, 3, 5, 0, -2, 3, 3]), (operator.add, "ABCDEFXYZ")]
        for combine, values in data:
            for n in range(1, len(values) + 1):
                query = build_disjoint(values[:n], combine)
                for left in range(n):
                    for right in range(left, n):
                        self.assertEqual(reduce(combine, values[left:right + 1]), query(left, right))


class ChoiceTests(unittest.TestCase):
    def test_height_bucket_collision(self):
        self.assertEqual(52 // 8, 54 // 8)
        self.assertTrue(passes_gate(52))
        self.assertFalse(passes_gate(54))
        for order in ((52, 54), (54, 52)):
            exact = [y for y in order if y - Fraction(104 * 157, 386) <= 10]
            self.assertEqual(exact, [y for y in order if passes_gate(y)])
            retained = {y // 8: y for y in order}
            self.assertEqual(order[-1] == 52, any(map(passes_gate, retained.values())))

    def test_relative_cost_bound(self):
        def certified(cost, lower):
            return lower > 0 and 100 * cost <= 115 * lower
        self.assertTrue(certified(115, 100))
        self.assertFalse(certified(116, 100))
        self.assertFalse(certified(115, 99))
        self.assertFalse(certified(0, 0))
        self.assertGreater(Fraction(1157, 274), Fraction(115, 100) * Fraction(1315, 386))

    def test_pass_counts_and_unsupported_reward(self):
        def layer_visits(n, width, limit):
            return min(n // width, limit) * n
        n = 100000
        price_visits = n * (1 + 30)
        self.assertLess(layer_visits(n, 1, 2), price_visits)
        self.assertGreater(layer_visits(n, 1, 200), price_visits)
        rewards = [0, 1, 4]
        price = 2
        scores = [reward - count * price for count, reward in enumerate(rewards)]
        self.assertEqual([0, -1, 0], scores)
        self.assertGreater(max(scores) + price, rewards[1])

    def test_one_evaluation_per_ordering(self):
        priorities = ReadCounter([7, 2, 7])
        self.assertEqual([1, 0, 2], sorted(range(3), key=priorities.__getitem__))
        priorities.values[2] = 1
        self.assertEqual([2, 1, 0], sorted(range(3), key=priorities.__getitem__))
        self.assertEqual(6, priorities.reads)

def select_gap(gaps, minimum_middle):
    winner = None
    calls = 0
    for pos, (left, right) in enumerate(gaps):
        if not left > right > 0:
            continue
        calls += 1
        if left + right < (minimum_middle << 1):
            continue
        if winner is None or right < winner[0]:
            winner = right, pos
    return winner, calls


class CandidateTests(unittest.TestCase):
    def test_signed_saving_at_observed_count_tie_and_full_passage(self):
        for passed, remaining, expected in ((5, 10, 10), (6, 10, 0), (10, 10, -40),
                                             (10, 4, 20), (0, 10, 60)):
            screened = 20 + sum(2 + (remaining if i < passed else 0) for i in range(10))
            self.assertEqual(expected, 10 * 10 - screened)

    def test_screening_cost_including_no_rejections(self):
        for survivors in range(11):
            gaps = [(6, 2), (3, 1)] * (survivors // 2) + [(3, 1)] * (survivors & 1)
            gaps += [(4, 4)] * (10 - survivors)
            winner, calls = select_gap(iter(gaps), 4)
            self.assertEqual((2, 0) if survivors >= 2 else None, winner)
            self.assertEqual(survivors, calls)
            filtered = 20 + 2 * len(gaps) + 10 * calls
            direct = 10 * len(gaps)
            self.assertEqual(10 * (survivors - 6), filtered - direct)
            if calls == len(gaps):
                self.assertEqual((140, 100), (filtered, direct))
                self.assertEqual(40, filtered - direct)

    def test_screening_can_change_the_remaining_work(self):
        gaps = [(6, 2), (3, 1)]
        winner, calls = select_gap(iter(gaps), 4)
        self.assertEqual((2, 0), winner)
        self.assertEqual(len(gaps), calls)
        direct = 10 * len(gaps)
        for remaining, delta in ((12, 8), (8, 0), (5, -6)):
            self.assertEqual(delta, 2 * len(gaps) + remaining * calls - direct)

    def test_streamed_choice_matches_full_evaluation(self):
        pairs = list(itertools.product(range(-1, 8), repeat=2))
        for inputs in (pairs, pairs[::-1], [(7, 3), (7, 3)], [(5, 0), (4, 4)], [(3, 1), (6, 2)]):
            feasible = [(b, i) for i, (a, b) in enumerate(inputs)
                        if a > b and b > 0 and Fraction(a + b, 2) >= 4]
            winner, calls = select_gap(iter(inputs), 4)
            self.assertEqual(min(feasible, default=None), winner)
            self.assertEqual(sum(a > b and b > 0 for a, b in inputs), calls)
