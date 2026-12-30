import itertools
import unittest
from collections import Counter
from functools import reduce
from operator import or_


class RankIndex:
    def __init__(self, keys, upper, cap, min_width=1):
        self.keys = tuple(keys)
        self.upper = upper
        self.min_width = min_width
        self.shift = max(0, upper.bit_length() - (cap.bit_length() - 1))
        buckets = (upper >> self.shift) + 1
        self.prefix = []
        if buckets > 1 and len(self.keys) >= min_width:
            self.prefix = [0] * (buckets + 1)
            for key in self.keys:
                self.prefix[(key >> self.shift) + 1] += 1
            for i in range(1, buckets + 1):
                self.prefix[i] += self.prefix[i - 1]

    def rank(self, x, lo=0, hi=None):
        n = len(self.keys)
        if hi is None:
            hi = n
        self.reads = 0
        if x < 0:
            return 0
        if lo == hi:
            return lo
        if x >= self.upper:
            return n
        if lo and self.key(lo) > x:
            return lo
        if hi < n and self.key(hi - 1) <= x:
            return hi
        if hi - lo >= self.min_width and self.prefix:
            bucket = x >> self.shift
            lo = max(lo, self.prefix[bucket])
            hi = min(hi, self.prefix[bucket + 1])
        while lo < hi:
            mid = (lo + hi) >> 1
            if self.key(mid) <= x:
                lo = mid + 1
            else:
                hi = mid
        return lo

    def key(self, i):
        self.reads += 1
        return self.keys[i]

    def check_hint(self, x, r):
        n = len(self.keys)
        return (0 <= r <= n and (r == 0 or self.keys[r - 1] <= x)
                and (r == n or self.keys[r] > x))


def differences(cost):
    return [b - a for a, b in zip(cost, cost[2:])]


def score(cost, price, k):
    return 2 * cost[k] - price * k


def minimum(cost, price):
    return min(score(cost, price, k) for k in range(len(cost)))


def choose_count(cost, price, counts):
    return min(counts, key=lambda k: (score(cost, price, k), -k))


class BoundaryTests(unittest.TestCase):
    def test_new_passes_for_a_known_bracket_and_one_proposal(self):
        for width in range(1, 34):
            for first in range(1, width) if width > 1 else (None,):
                counts = []
                for cut in range(1, width + 1):
                    left, right, calls = 0, width, 0
                    while right - left > 1:
                        price = first if calls == 0 else (left + right) // 2
                        self.assertLess(left, price)
                        self.assertLess(price, right)
                        if price < cut:
                            left = price
                        else:
                            right = price
                        calls += 1
                        if calls == 1:
                            gap = right - left
                    self.assertEqual((cut - 1, cut), (left, right))
                    self.assertLessEqual(calls, 1 + (gap - 1).bit_length() if width > 1 else 0)
                    counts.append(calls)
                larger = max(first, width - first) if first else 0
                self.assertEqual(1 + (larger - 1).bit_length() if first else 0, max(counts))

    def test_java_partition_rank_and_midpoint_at_int_limits(self):
        maximum = (1 << 31) - 1
        lengths = (0, 1, 2, 3, (1 << 30) + 1, maximum - 1, maximum)
        for n in lengths:
            self.assertEqual((n + 1) // 2, n - (n >> 1))
            for lo in lengths:
                if lo <= n:
                    mid = lo + ((n - lo) >> 1)
                    self.assertEqual((lo + n) // 2, mid)
                    self.assertTrue(lo <= mid <= n)
                    if lo < n:
                        self.assertLess(mid, n)

    def test_signed_and_fractional_halves_need_their_own_rounding(self):
        def truncate_half(value):
            return -((-value) // 2) if value < 0 else value // 2

        self.assertEqual(-1, truncate_half(-3))
        self.assertEqual(-2, -3 >> 1)
        self.assertEqual(2147483646, (-3 & 0xffffffff) >> 1)
        maximum = (1 << 31) - 1
        for a, b, mean in ((-1 - maximum, maximum, -0.5), (maximum, maximum, maximum), (0, 1, 0.5)):
            self.assertEqual(mean, (a + b) / 2.0)

    def test_sorted_lists_and_moving_thresholds(self):
        for size in range(7):
            for keys in itertools.combinations_with_replacement(range(6), size):
                for cap in (1, 3, 8):
                    index = RankIndex(keys, 5, cap)
                    self.assertLessEqual(len(index.prefix), cap + 1)
                    lo, hi = 0, size
                    for x in (2, 4, 3):
                        rank = index.rank(x, lo, hi)
                        self.assertEqual(sum(k <= x for k in keys), rank)
                        if x == 2:
                            lo = rank
                        else:
                            hi = rank
                    for x in range(6, -2, -1):
                        self.assertEqual(sum(k <= x for k in keys), index.rank(x))

    def test_empty_bucket_plateau_and_stale_hint(self):
        index = RankIndex([2, 5, 5, 9, 17, 19], 19, 8)
        self.assertEqual([0, 1, 3, 4, 4, 6], index.prefix)
        self.assertEqual(3, index.rank(5))
        self.assertEqual(4, index.rank(14))
        self.assertEqual(0, index.reads)
        self.assertEqual(4, index.rank(15, lo=4))
        self.assertEqual(1, index.reads)
        self.assertEqual(3, index.rank(5, hi=3))
        self.assertEqual(1, index.reads)
        self.assertEqual(3, index.rank(6, lo=3, hi=3))
        self.assertEqual(0, index.reads)
        self.assertTrue(index.check_hint(5, 3))
        self.assertFalse(index.check_hint(4, 3))
        self.assertEqual(1, index.rank(4))
        replacement = RankIndex([2, 5, 8, 9, 17, 19], 19, 8)
        self.assertFalse(replacement.check_hint(5, 3))
        self.assertEqual(2, replacement.rank(5))

    def test_skewed_keys_and_large_domain(self):
        keys = [1 + (i + 1) // 32 for i in range(511)]
        index = RankIndex(keys, 512, len(keys) >> 1)
        self.assertEqual((3, 66), (index.shift, len(index.prefix)))
        self.assertEqual([0, 223, 479, 511], index.prefix[:4])
        self.assertEqual(415, index.rank(13))
        self.assertEqual(319, index.rank(10, hi=415))
        for upper in (512, (1 << 31) - 1):
            clustered = RankIndex([5] * 511, upper, 255)
            self.assertLessEqual(len(clustered.prefix), 256)
            self.assertEqual(0, clustered.rank(4))
            self.assertEqual(9, clustered.reads)
            self.assertEqual(511, clustered.rank(5))
        self.assertEqual(3, RankIndex([0, 0, 0], 0, 2).rank(0))

    def test_only_broad_intervals_use_the_directory(self):
        small = RankIndex([1, 3, 7], 7, 8, min_width=4)
        self.assertFalse(small.prefix)
        self.assertEqual(2, small.rank(5))
        wide = RankIndex([1, 3, 7, 7], 7, 8, min_width=4)
        self.assertTrue(wide.prefix)
        self.assertEqual(2, wide.rank(5))
        self.assertEqual(0, wide.reads)
        self.assertEqual(2, wide.rank(5, lo=1, hi=3))
        self.assertGreater(wide.reads, 2)

    def test_ordered_two_step_differences(self):
        for size in range(2, 8):
            for cost in itertools.combinations_with_replacement(range(6), size):
                keys = differences(cost)
                if keys != sorted(keys):
                    continue
                index = RankIndex(keys, 5, 4)
                for price in range(7):
                    r = index.rank(price)
                    exact = choose_count(cost, price, range(size))
                    self.assertEqual(exact, choose_count(cost, price, (r, r + 1)))
                    self.assertEqual(exact, minimum(cost, price) - minimum(cost, price + 1))

    def test_early_recovery_and_adjacent_prices_charge_only_new_calls(self):
        rewards = [0, 9, 14, 17]
        limit = 2

        def probe(price):
            return max((reward - price * count, count) for count, reward in enumerate(rewards))

        known = {price: probe(price) for price in (2, 6)}
        self.assertEqual({2: (11, 3), 6: (3, 1)}, known)
        for need_pair, expected in ((False, [4]), (True, [4, 3])):
            answers = known.copy()
            left, right = sorted(answers)
            while right - left > 1:
                price = (left + right) // 2
                value, count = answers[price] = probe(price)
                if count == limit and not need_pair:
                    break
                if count > limit:
                    left = price
                else:
                    right = price
            self.assertEqual(expected, list(answers)[len(known):])
            self.assertEqual(max(rewards[:limit + 1]), answers[4][0] + 4 * limit)
            if need_pair:
                self.assertEqual((3, 4), (left, right))
                self.assertEqual((8, 3), answers[left])

    def test_adjacent_prices_with_and_without_an_interior_switch(self):
        cost = [0, 3, 3, 8, 8]
        self.assertEqual([-4, -8], [minimum(cost, price) for price in (5, 6)])
        cost = [0, 1, 1, 1]
        self.assertEqual(1, minimum(cost, 0) - minimum(cost, 1))
        self.assertEqual([0, 3], [choose_count(cost, p, range(4)) for p in (0, 1)])

    def test_fractional_price_interval_can_cross_an_integer_tie(self):
        cost = [0, 1, 3]
        prices = (1.5, 2.5)
        winners = [choose_count(cost, p, range(len(cost))) for p in prices]
        self.assertEqual([0, 1], winners)
        self.assertEqual(0.5, minimum(cost, prices[0]) - minimum(cost, prices[1]))

    def test_separate_parity_orders_do_not_imply_one_order(self):
        cost = [0, 3, 5, 6, 12, 12]
        keys = differences(cost)
        self.assertEqual([5, 7], keys[::2])
        self.assertEqual([3, 6], keys[1::2])
        r = sum(key <= 4 for key in keys)
        self.assertEqual(3, choose_count(cost, 4, range(len(cost))))
        self.assertNotIn(3, (r, r + 1))
        choices = [i + 2 * sum(d <= 4 for d in keys[i::2]) for i in (0, 1)]
        self.assertEqual(3, choose_count(cost, 4, choices))


def suffix_layers(labels, edges, word, work):
    positions = {}
    for v, label in enumerate(labels):
        positions.setdefault(label, set()).add(v)
    layers = [None] * len(word)
    for i in range(len(word) - 1, -1, -1):
        work["layers"] += 1
        candidates = positions.get(word[i], set())
        if i + 1 < len(word):
            candidates = {v for v in candidates if any(u in layers[i + 1] for u in edges[v])}
        if not candidates:
            return None
        layers[i] = candidates
    return layers


def find_path(labels, edges, word, budget):
    work = Counter()
    occupied = set()
    layers = None

    def visit(v, i):
        nonlocal budget
        if i + 1 == len(word):
            return True
        if layers is None:
            if budget == 0:
                return None
            budget -= 1
            work["expansions"] += 1
        occupied.add(v)
        try:
            for u in edges[v]:
                if u in occupied or labels[u] != word[i + 1]:
                    continue
                if layers is not None and u not in layers[i + 1]:
                    continue
                outcome = visit(u, i + 1)
                if outcome is not False:
                    return outcome
            return False
        finally:
            occupied.remove(v)

    starts = [v for v, label in enumerate(labels) if label == word[0]
              and (len(word) == 1 or any(labels[u] == word[1] for u in edges[v]))]
    for k, start in enumerate(starts):
        outcome = visit(start, 0)
        if outcome is True:
            return True, work, occupied
        if outcome is None:
            work["retry"] += 1
            layers = suffix_layers(labels, edges, word, work)
            if layers is None:
                break
            for v in itertools.islice(starts, k, None):
                if v in layers[0]:
                    work["exact_starts"] += 1
                    if visit(v, 0):
                        return True, work, occupied
            break
    return False, work, occupied


def chain(size):
    return [tuple(u for u in (v - 1, v + 1) if 0 <= u < size) for v in range(size)]


def failed_requirements(vertex, branches):
    if None in branches:
        return None
    return reduce(or_, branches, 0) & ~(1 << vertex)


class PathTests(unittest.TestCase):
    def test_replacement_peak_distinguishes_shared_graph_and_overlap(self):
        graph, layers, workspace = 13, 5, 2
        old = graph + layers + workspace
        for release, build, expected in ((graph + layers, graph + layers, 20),
                                         (0, graph + layers, 38), (0, layers, 25)):
            live = [old, old - release, old - release + build, old]
            self.assertEqual(expected, max(live))

    def test_lookup_limit_does_not_bound_retained_sets(self):
        for depth in range(7):
            keys = [tuple(2 * i + branch for i, branch in enumerate(path))
                    for path in itertools.product(range(2), repeat=depth)]
            for capacity in (0, 1, 3, None):
                records = {}
                for key in keys:
                    inspected = list(itertools.islice(records, 1))
                    self.assertLessEqual(len(inspected), 1)
                    records[key] = False
                    if capacity is not None and len(records) > capacity:
                        records.pop(next(iter(records)))
                count = 1 << depth
                self.assertEqual(count if capacity is None else min(count, capacity), len(records))

    def test_visits_and_occupied_keys_at_one_junction(self):
        for depth in range(7):
            forks = [(2 * i, 2 * i + 1) for i in range(depth)]
            prefixes = list(itertools.product(*forks))
            keys = {frozenset(path) for path in prefixes}
            self.assertEqual(1 << depth, len(prefixes))
            self.assertEqual(len(prefixes), len(keys))
        orders = list(itertools.permutations(range(3)))
        self.assertEqual(6, len(orders))
        self.assertEqual(1, len({frozenset(path) for path in orders}))

    def test_walk_and_simple_path(self):
        edges = chain(4)
        self.assertEqual([{0}, {1}, {0, 3}], suffix_layers("ABXA", edges, "ABA", Counter()))
        for labels, expected in (("ABXA", False), ("ABAX", True)):
            for budget in (0, 1, 2, 30):
                actual, work, occupied = find_path(labels, edges, "ABA", budget)
                self.assertEqual(expected, actual)
                self.assertLessEqual(work["expansions"], budget)
                self.assertFalse(occupied)
                if budget in (0, 30):
                    self.assertEqual(int(budget == 0), work["retry"])

    def test_zero_budget_retries_the_only_viable_start(self):
        found, work, occupied = find_path("ABCAB", chain(5), "ABC", 0)
        self.assertTrue(found)
        self.assertEqual(0, work["expansions"])
        self.assertEqual(1, work["retry"])
        self.assertEqual(1, work["exact_starts"])
        self.assertFalse(occupied)

    def test_retry_current_start_with_unexplored_sibling(self):
        edges = [(1, 2), (3,), (4,), (), (5,), ()]
        found, work, occupied = find_path("ABBCCD", edges, "ABCD", 2)
        self.assertTrue(found)
        self.assertEqual(2, work["expansions"])
        self.assertEqual(1, work["exact_starts"])
        self.assertFalse(occupied)

    def test_directed_edges_later_start_and_terminal_budget(self):
        edges = [(1,), (2,), (), (4,), (5,), ()]
        found, work, occupied = find_path("ABXABC", edges, "ABC", 1)
        self.assertTrue(found)
        self.assertFalse(occupied)
        self.assertEqual(1, work["retry"])
        self.assertEqual(1, work["exact_starts"])
        self.assertFalse(find_path("ABXABC", edges, "CBA", 0)[0])
        found, work, _ = find_path("ABC", chain(3), "ABC", 2)
        self.assertTrue(found)
        self.assertEqual(0, work["layers"])

    def test_empty_interior_layer_and_first_move_filter(self):
        found, work, _ = find_path("ABXXC", chain(5), "ABC", 0)
        self.assertFalse(found)
        self.assertEqual(2, work["layers"])
        self.assertEqual(0, work["exact_starts"])
        found, work, _ = find_path("AXB", chain(3), "AB", 0)
        self.assertFalse(found)
        self.assertEqual(0, sum(work.values()))

    def test_all_binary_two_by_two_grids_against_distinct_vertex_permutations(self):
        edges = [(1, 2), (0, 3), (0, 3), (1, 2)]
        for length in range(1, 5):
            paths = [path for path in itertools.permutations(range(4), length)
                     if all(v in edges[u] for u, v in zip(path, path[1:]))]
            for labels in itertools.product("AB", repeat=4):
                valid = {tuple(labels[v] for v in path) for path in paths}
                for word in itertools.product("AB", repeat=length):
                    for budget in (0, 1, 3, 100):
                        found, work, occupied = find_path(labels, edges, word, budget)
                        self.assertEqual(word in valid, found, (labels, word, budget))
                        self.assertFalse(occupied)
                        self.assertLessEqual(work["expansions"], budget)

    def test_union_uses_every_branch_and_excludes_current_vertex(self):
        x, y, current = 1 << 3, 1 << 65, 1 << 7
        required = failed_requirements(7, [0, x, current | y])
        self.assertEqual(x | y, required)
        for occupied in (0, x, y, x | y, x | y | (1 << 70)):
            self.assertEqual(bool(occupied & x and occupied & y), required & ~occupied == 0)
        self.assertEqual(0, failed_requirements(7, [0, current]))
        self.assertIsNone(failed_requirements(7, [x, None]))


WORD_MASK = (1 << 64) - 1


def shifted_neighbors(source, w, distance):
    def get(j):
        return source[j] if 0 <= j < len(source) else 0

    q, shift = divmod(distance, 64)
    bits = (get(w - q) << shift) | (get(w + q) >> shift)
    if shift:
        bits |= get(w - q - 1) >> (64 - shift)
        bits |= get(w + q + 1) << (64 - shift)
    return bits & WORD_MASK


def grid_step(frontier, allowed, stride):
    return [(shifted_neighbors(frontier, w, 1) | shifted_neighbors(frontier, w, stride)) & mask
            for w, mask in enumerate(allowed)]


class WordTests(unittest.TestCase):
    def test_vertical_carry_both_ways(self):
        self.assertEqual(1 << 21, shifted_neighbors([1 << 63, 0], 1, 22))
        self.assertEqual(1 << 63, shifted_neighbors([0, 1 << 21], 0, 22))

    def test_grid_edges_word_boundaries_and_padding(self):
        for stride in (3, 7, 22, 63, 64, 65):
            cells = {(r, c): r * stride + c for r in range(1, 4) for c in range(1, stride - 1)}
            size = (5 * stride + 63) >> 6

            def pack(indices):
                words = [0] * size
                for i in indices:
                    words[i >> 6] |= 1 << (i & 63)
                return words

            allowed = pack(cells.values())
            for (r, c), pos in cells.items():
                neighbors = [cells[p] for p in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                             if p in cells]
                self.assertEqual(pack(neighbors), grid_step(pack([pos]), allowed, stride))
            self.assertEqual(allowed, grid_step(allowed, allowed, stride))
            self.assertEqual([0] * size, grid_step(allowed, [0] * size, stride))
