"""Accuracy must expose empty denominators and incomplete reviews. ADR-0043."""
from pathlib import Path
import runpy
import unittest

FOLDER = Path(__file__).resolve().parents[2] / "capabilities/v212"
evaluate = runpy.run_path(str(FOLDER / "metrics212.py"))["evaluate"]


class MetricTests(unittest.TestCase):
    def setUp(self):
        self.a = dict(i=1, support=1, hit=False, lang="en", target="a",
                      emitted=[], false_control=False, term=1, whole=[])
        self.b = dict(self.a, i=2, support=0.5, hit=False, lang="zh", term=0)

    def test_denominators(self):
        r = evaluate([self.a, self.b], {"a"}, {})
        self.assertEqual((r["content"], r["legacy"]), (75.0, 10.0))
        self.assertIsNone(r["precision"]["percent"])
        self.assertEqual(r["direct_recall"]["of"], 1)
        self.assertEqual(r["structural"]["of"], 1)
        self.assertEqual(r["natural"]["of"], 2)
        self.assertIsNone(evaluate([self.b], set(), {})["direct_recall"]["percent"])

    def test_review_gap(self):
        a = dict(self.a, emitted=[("natural", "x", "a"), ("natural", "x", "a")])
        b = dict(self.b, emitted=[("control", "y", "a")], false_control=True)
        r = evaluate([a, b], set(), {(1, "a"): True})
        self.assertIsNone(r["legacy"])
        self.assertIsNone(r["precision"])
        r = evaluate([a, b], {"b"}, {(1, "a"): True, (2, "a"): False})
        self.assertEqual(r["precision"], {"n": 1, "of": 2, "percent": 50})
        self.assertEqual(r["false_controls"]["n"], 1)
        self.assertEqual(r["natural"]["n"], 0)

    def test_invalid(self):
        for rows in ([], [self.a, self.a], [dict(self.a, support=True)], [dict(self.a, support=0.3)]):
            with self.assertRaises(ValueError):
                evaluate(rows, set(), {})
        with self.assertRaises(ValueError):
            evaluate([self.a], set(), {(2, "a"): True})


class BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from collections import defaultdict
        ns = {"defaultdict": defaultdict}
        for filename in ("vocabulary212.py", "schemas212.py"):
            exec(compile((FOLDER / filename).read_bytes(), filename, "exec"), ns)
        cls.bind = staticmethod(ns["_bind212"])
        cls.schemas = ns["_SCHEMAS212"]

    def test_only_live_direct_edges(self):
        a, b = "definition.o:one@1", "gear.repair@1"
        nodes = {a: dict(id="definition.o:one", title="Repair Cost", version="1", level="L2", parents=["doc"]),
                 b: dict(id="gear.repair", version="1", level="L1")}
        edge = {"kind": "supports", "from": a, "to": b}
        self.assertTrue(self.bind(dict(nodes=nodes, edges=[edge])))
        for bad in ([], [dict(edge, kind="related")], [dict(edge, to="gear.repair@2")],
                    [dict(edge, to=a, **{"from": b})]):
            self.assertFalse(self.bind(dict(nodes=nodes, edges=bad)))
        for patch in (dict(version="2"), dict(parents=[]), dict(level="L3")):
            self.assertFalse(self.bind(dict(nodes={**nodes, a: dict(nodes[a], **patch)}, edges=[edge])))
        other = "definition.o:two@1"
        nodes[other] = dict(nodes[a], id="definition.o:two")
        self.assertFalse(self.bind(dict(nodes=nodes, edges=[edge, {**edge, "from": other}])))

    def test_registered_routes(self):
        import json
        from zipfile import ZipFile
        for mode in ("author", "evaluation"):
            path = FOLDER.parents[1] / "releases/v2.12" / mode / "bundle.zip"
            with ZipFile(path) as package:
                view = json.loads(package.read("view.json"))
            paths = self.bind(view)
            resolved = {(k, view["nodes"][ref]["title"]) for choices in paths.values()
                        for ref, k, roles in choices}
            expected = {(key, title) for key, title, _ in self.schemas}
            self.assertEqual(expected, resolved)
