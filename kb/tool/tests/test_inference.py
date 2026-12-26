"""Candidate inference and isolated evaluation regressions. ADR-0053."""
import gzip
from pathlib import Path
import re
import unittest
from unittest.mock import patch

if __package__:
    from .support import TOOL, cli, parse, read, write, Case, digest
else:
    from support import TOOL, cli, parse, read, write, Case, digest

from local_kb.inference_source import prepare, project
from local_kb.screening import infer, assemble
from mechanic_infer import check

ASSESSMENT = TOOL.parents[1] / "assessments/mechanic-coverage"


class InferenceTests(Case):
    @classmethod
    def setUpClass(cls):
        cls.data = prepare()

    def test_fixed_inventory_without_scoring_labels(self):
        base = project()
        self.assertEqual(len(base["items"]), 39)
        self.assertEqual(len(base["guides"]), 44)
        self.assertEqual(len(self.data["items"]), 64)
        self.assertFalse(self.data["h2_eligible"])
        self.assertFalse(set(self.data) & {"cases","evaluation","labels","graph"})
        for key,item in self.data["items"].items():
            self.assertEqual(len(item["profile"]), 8)
            if key in base["items"]:
                self.assertEqual(item, base["items"][key])
        for group in ("terms","genres","missing","secondary"):
            for entry in self.data["rules"][group].values():
                for term in entry["terms"] if isinstance(entry, dict) else entry:
                    re.compile(term)

    def test_no_author_or_benchmark_dependency(self):
        original = Path.read_bytes
        def guarded(path):
            self.assertFalse(set(path.parts) & {"assessments","logs","releases","capabilities"})
            self.assertNotEqual(path.name, "connections.json")
            return original(path)
        with patch.object(Path, "read_bytes", guarded):
            data = prepare()
            self.assertEqual(len(data["items"]),64)

    def test_corpus_has_100_distinct_frozen_inputs(self):
        labels = read(ASSESSMENT/"reference.json")
        texts = parse(gzip.decompress((ASSESSMENT/"gdds.json.gz").read_bytes()))
        hashes = [digest(text.encode()) for text in texts]
        self.assertEqual(len(set(hashes)), 100)
        self.assertEqual(hashes, [r["sha256"] for r in labels])
        self.assertEqual(sum(r["path"].startswith("gdds/big/") for r in labels), 50)

    def test_draft_behavior_and_negation(self):
        for title in ("## High-Concept", "## Game Essentials", "## Overview"):
            doc = title+"\nA melee duel with a cancel window. No projectile or weapon."
            result = infer(self.data, doc)
            self.assertEqual(result["loops"][0], "melee")
            self.assertNotIn("projectile", result["loops"])
            self.assertIn("skeleton.combo@0.4.0", result["suggestions"][0]["members"])
            self.assertFalse(result["h2_eligible"])
        self.assertEqual(infer(self.data, "No projectile.")["status"], "unresolved")
        self.assertNotIn("projectile", infer(self.data, "Press the arrow keys.")["loops"])

    def test_unknown_mechanism_survives_partial_match(self):
        result = infer(self.data, "An adventure where I tame wild animals and shoot a projectile.")
        self.assertEqual(result["status"], "partial")
        self.assertIn("tame", result["gaps"])
        self.assertTrue(result["suggestions"])
        self.assertTrue(all(not x["initialize"] for x in result["suggestions"]))

    def test_compatibility_probes(self):
        probes = read(ASSESSMENT/"compatibility.json")
        self.assertEqual(len(probes),24)
        for probe in probes:
            with self.subTest(probe=probe):
                expected = probe["expected"]
                result = assemble(self.data, probe["members"], probe.get("phases"), probe.get("bindings"))
                self.assertFalse(result["h2_eligible"])
                if expected == "review":
                    self.assertEqual(result["status"],"review")
                    self.assertTrue(result["initialize"])
                    self.assertEqual(result["destroy"],result["initialize"][::-1])
                else:
                    self.assertEqual(result["status"],"blocked")
                    self.assertFalse(result["initialize"] or result["settlement"])
                    if expected == "provider":
                        self.assertTrue(result["gaps"][0].startswith("provider:"))
                    else:
                        self.assertIn(expected, [c[0] for c in result["conflicts"]])

    def test_dependency_and_signature(self):
        out = assemble(self.data, ["market","combo"], {"combo":"fight"})
        self.assertEqual(out["added"], ["melee"])
        self.assertEqual(out["routes"][0]["signal"]["name"], "strike_resolved")
        self.assertLess(out["initialize"].index("skeleton.melee@0.3.0"),
                        out["initialize"].index("skeleton.combo@0.4.0"))
        self.assertEqual(out["phases"]["melee"],"fight")
        self.assertTrue(out["needs_adapter"])
        bad = assemble(self.data, ["vehicle","ranking"], {"ranking":"other"})
        self.assertEqual(bad["status"],"blocked")

    def test_invalid_requests(self):
        r = "skeleton.ball@0.4.0"
        for request in [{"members":[r,r]}, {"members":["skeleton.combo@0.4.0"]},
                        {"members":[r],"h2":True},{"members":["skeleton.ball@0.3.0"]},
                        {"members":[r],"phases":{"alien":"play"}},
                        {"members":[r],"bindings":{"ball":{"inputs":{"fake":"fire"}}}}]:
            with self.assertRaises(ValueError):
                check(self.data, request)

    def test_cli(self):
        f = self.temp / "design.md"
        f.write_text("\u4fef\u89c6\u79fb\u52a8\uff0c\u98de\u884c\u5b50\u5f39\uff0c\u88c5\u5907",encoding="utf-8")
        result = cli("infer",str(f),script="mechanic_infer.py",root=None)
        self.assertEqual(result.returncode,0,result.stderr)
        d = parse(result.stdout)
        self.assertIn("skeleton.projectile@0.4.0",d["suggestions"][0]["members"])
        self.assertFalse(d["h2_eligible"])
        write(f, {"members":["skeleton.vehicle@0.4.0","skeleton.circuit_drive@0.2.0"]})
        blocked = cli("check",str(f),script="mechanic_infer.py",root=None)
        self.assertEqual(blocked.returncode,2,blocked.stderr)
        self.assertFalse(parse(blocked.stdout)["initialize"])
