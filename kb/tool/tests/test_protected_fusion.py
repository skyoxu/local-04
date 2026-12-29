"""Ranking contracts for the opt-in v2.17 experiment (ADR-0040, ADR-0045)."""
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v217"))
DENSE = list(range(30))


class ProtectedRanking(unittest.TestCase):
    def test_anchor_even_when_weaker_votes_agree(self):
        from protected217 import select
        other = DENSE[1:]
        self.assertNotEqual(select(DENSE, other, "hybrid")[0], 0)
        for arm in ("leader", "protected"):
            self.assertEqual(select(DENSE, other, arm)[0], 0)

    def test_no_evidence_and_same_rankings(self):
        from protected217 import ARMS, select
        for arm in ARMS:
            for other in ([], DENSE, DENSE[:3]):
                self.assertEqual(select(DENSE, other, arm), DENSE)

    def test_disjoint_routes(self):
        from protected217 import select
        other = list(range(30, 60))
        result = select(DENSE, other, "protected")
        self.assertEqual(set(result), set(DENSE[:25] + other[:5]))
        self.assertEqual(result[:10], [0, 30, 1, 31, 2, 32, 3, 33, 4, 34])

    def test_short_lists_and_overlap(self):
        from protected217 import select
        for n in range(6):
            other = [80, 23, 24, 59, 3][:n]
            result = select(DENSE, other, "protected")
            self.assertEqual(len(set(result)), 30)
            self.assertTrue(set(other[:3]) <= set(result[:10]))
            self.assertTrue(set(other) <= set(result))
            self.assertTrue(set(DENSE[:25]) <= set(result))

    def test_random_rankings_against_independent_truncation(self):
        from protected217 import select
        rng = Random(217)
        for _ in range(320):
            dense = rng.sample(range(62), 30)
            other = rng.sample(range(62), rng.randrange(31))
            votes = {}
            for route in [dense, other]:
                for pos, idx in enumerate(route):
                    votes[idx] = votes.get(idx, 0) + 1 / (61 + pos)
            ideal = sorted(votes, key=lambda i: -votes[i])
            self.assertEqual(select(dense, other, "dense"), dense)
            self.assertEqual(select(dense, other, "hybrid"), ideal[:30])
            ideal.remove(dense[0])
            ideal.insert(0, dense[0])
            self.assertEqual(select(dense, other, "leader"), ideal[:30])
            for k, a, b in [(30, 25, 5), (10, 5, 3)]:
                required = set(dense[:a] + other[:b])
                while len(ideal) > k:
                    ideal.remove(next(i for i in reversed(ideal) if i not in required))
                if k == 30:
                    pool = list(ideal)
            expected = ideal + [i for i in pool if i not in ideal]
            self.assertEqual(select(dense, other, "protected"), expected)

    def test_invalid_ranks(self):
        from protected217 import select
        for a, b in [(DENSE[:-1], []), (DENSE + [30], []), (DENSE, DENSE + [30]),
                     (DENSE, [1, 1]), (DENSE, [True]), (DENSE, [-1]),
                     (DENSE, [None]), ([0] * 30, []), (DENSE, [1.5])]:
            with self.assertRaises(ValueError):
                select(a, b, "protected")
        with self.assertRaises(ValueError):
            select(DENSE, [], "unknown")

    def test_inputs_are_not_mutated(self):
        from protected217 import select
        a = DENSE.copy()
        b = a[::-1]
        self.assertEqual(select(a, b, "protected"), select(a, b, "protected"))
        self.assertEqual(a, DENSE)
        self.assertEqual(b, DENSE[::-1])

    def test_index_matches_strategy(self):
        from protected217 import search
        from types import SimpleNamespace
        for backend, arm in [(object(), "dense"), (None, "leader"), (None, "protected"), (None, "hybrid")]:
            with self.assertRaises(ValueError):
                search(SimpleNamespace(lex=backend), "input", arm)

    def test_protocol(self):
        from measure217 import manifest, START, sources
        panel = manifest()
        self.assertEqual(START, sources())
        self.assertEqual(set(panel["groups"]), {"prior", "native", "new"})
        ids = set()
        for group in panel["groups"].values():
            self.assertEqual(len(group), 24)
            for lang in ("zh", "en"):
                self.assertEqual(sum(t["lang"] == lang for t in group), 12)
            for item in group:
                ids.add(item["sha256"])
                self.assertNotEqual(item["line_hash"], item["control_hash"])
        self.assertEqual(len(ids), 72)

    def test_timing_including_negative_and_setup(self):
        from score217 import validate_timing, latency
        from copy import deepcopy
        valid = {"wall_ms": 1, "cpu_ms": 0}
        rows = [{"timing": valid.copy()} for _ in range(2)]
        record = dict(setup=valid.copy(), warmup=valid.copy(), peak=1,
                      rows=rows, latency=latency(rows[::2]))
        validate_timing(record)
        for bad in [False, True, -1, 0, float("inf"), float("nan")]:
            with self.assertRaises(ValueError):
                validate_timing(dict(record, peak=bad))
            for key in ("warmup", "setup", 0, 1):
                r = deepcopy(record)
                point = r[key] if isinstance(key, str) else r["rows"][key]["timing"]
                point["wall_ms"] = bad
                with self.assertRaises(ValueError):
                    validate_timing(r)
        for bad in [-1, True, float("nan")]:
            r = deepcopy(record)
            r["rows"][1]["timing"]["cpu_ms"] = bad
            with self.assertRaises(ValueError):
                validate_timing(r)
