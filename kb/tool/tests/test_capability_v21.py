"""Incremental checks for the v2.1 acceptance delta. ADR-0041."""
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[2] / "capabilities/v21"
sys.path.insert(0, str(HERE))
try:
    from scopes import compare, overlap
    from reader21 import turret_context
finally:
    sys.path.remove(str(HERE))
    sys.path.remove(str(HERE.parent))


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf8"))


def values(response, prop="progression"):
    return [next(r for r in point["results"] if r["property"] == prop) for point in response["points"]]


class IncrementalChecks(unittest.TestCase):
    def test_t04_context_guard(self):
        for test, _, zh, en, _, expected in load("cases.json"):
            if test == "T04c" or (test == "T04b" and expected == "equivalent"):
                self.assertEqual(expected, turret_context(zh, "D"))
                self.assertEqual("equivalent", turret_context(en, "D"))
                self.assertIsNone(turret_context(zh, "C"))
        self.assertIsNone(turret_context("Shared power bank", "D"))
        self.assertIsNone(turret_context("Cooldown", "D"))
        self.assertEqual("insufficient", turret_context("Each turret recovers independently after 3 s", "D"))
        self.assertEqual("insufficient", turret_context("Does each turret recover independently?", "D"))
        self.assertEqual("different_effect", turret_context("All turrets share a cooldown", "D"))

    def test_t06a_distinct_rules_and_source_boundaries(self):
        for source in ("a2z", "glb"):
            records = [s.split("|") for s in (HERE / (source + ".psv")).read_text(encoding="utf8").splitlines()]
            claims = [s.split("|") for s in (HERE / (source + "-rules.psv")).read_text(encoding="utf8").splitlines()]
            names = {row[0] for row in records}
            self.assertEqual(len(records), len(names))
            self.assertEqual(len(claims), len({(r[0], r[3]) for r in claims}))
            for name, lo, hi, _, claim in claims:
                self.assertIn(name, names)
                self.assertTrue(1 <= int(lo) <= int(hi) and len(claim.split()) > 3)
            if source == "a2z":
                self.assertEqual(names, {c[0] for c in claims})
                rows = {r[3]: r[1:3] for r in claims if r[0] == "bin_bit"}
                self.assertEqual(rows["feedback"], rows["advance"])
                self.assertEqual(["55", "56"], rows["priority"])

    def ordered(self, request):
        snapshot = deepcopy(request)
        expected = compare(request)
        for order in permutations(request["settings"]):
            self.assertEqual(expected, compare(dict(request, settings=list(order))))
        self.assertEqual(request, snapshot)
        return expected

    def test_t06b_restore_and_separate_clock(self):
        request = load("scenarios.json")["T06b"]
        result = self.ordered(request)
        self.assertEqual(["real", "turn", "turn", "turn", "real", "real"],
                         [r["value"] for r in values(result)])
        self.assertEqual([None, None, "real", None, None, None],
                         [r["value"] for r in values(result, "countdown")])
        self.assertEqual(["design.battle"], values(result)[2]["selected"])
        request["settings"][1]["authority"] = "confirmed"
        self.assertEqual("conflict", values(self.ordered(request))[2]["status"])
        request["settings"].pop(1)
        self.assertEqual("real", values(self.ordered(request))[2]["value"])

    def test_t06c_conflict_intersection_explicit_choice(self):
        request = load("scenarios.json")["T06c"]
        before = values(self.ordered(request))
        self.assertEqual(["outside", "selected", "conflict", "selected", "outside", "selected"],
                         [r["status"] for r in before])
        self.assertIsNone(before[2]["value"])
        a, b = request["settings"]
        conflict, = before[2]["differences"]
        self.assertEqual({a["source"], b["source"]}, {conflict["left"]["source"], conflict["right"]["source"]})
        self.assertEqual("partial", conflict["relation"])
        self.assertEqual({"phase": ["event"], "scene": ["battle"]}, conflict["intersection"])
        for choice in ("real", "turn"):
            override = dict(a, authority="override", source="explicit", scope=conflict["intersection"], value=choice)
            after = values(self.ordered(dict(request, settings=[a, b, override])))
            self.assertEqual([None, "turn", choice, "turn", None, "real"], [r["value"] for r in after])

    def test_t06c_missing_scope_is_not_permission(self):
        request = load("scenarios.json")["T06c"]
        request["settings"][1]["scope"] = None
        self.assertEqual("unknown", values(self.ordered(request))[1]["status"])
        self.assertEqual("unknown", values(compare(dict(request, points=[{}])))[0]["status"])
        self.assertEqual(("disjoint", None), overlap({"x": ["a"]}, {"x": ["b"]}))
        self.assertEqual(("contained", {"x": ["a"]}), overlap({}, {"x": ["a"]}))
        self.assertEqual(("partial", {"x": ["a"]}), overlap({"x": ["a", "b"]}, {"x": ["c", "a"]}))
        request["settings"][1]["object"] = "unrelated"
        self.assertEqual("turn", values(compare(request))[1]["value"])
