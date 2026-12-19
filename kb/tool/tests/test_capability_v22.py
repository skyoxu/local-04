"""Regression and boundary checks for the v2.2 cohort. ADR-0042."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2] / "capabilities/v22"


def module(name):
    spec = importlib.util.spec_from_file_location("v22_" + name, ROOT / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


reader = module("reader")
with patch.dict(sys.modules, reader=reader), patch.object(sys, "path", sys.path[:]):
    review = module("review")


def stub():
    keys = (ROOT / "material.keys").read_text("utf-8").splitlines()
    return dict(decisions=[dict(key=k, decision="material") for k in keys])


def sample():
    key = "gdi:test"
    doc = dict(key=key, source="gdi", revision="0" * 40, sha256="1" * 64)
    nodes = {}
    for name, level in [("first", "L2"), ("second", "L2"), ("term", "L1")]:
        node = dict(id=name, version="0.1.0", level=level, parents=[key], lifecycle="candidate")
        nodes[name + "@0.1.0"] = dict(node, sha256=reader.fingerprint(node))
    first, second, term = nodes
    edges = [review.support(doc, "/summary", ref, term, "definition", "example", ref)
             for ref in (first, second)]
    return dict(catalog_version="2026.12.3", mode="evaluation", filter_sha256="2" * 64, schema=reader.VIEW,
                sources={"gdi": dict(revision=doc["revision"], license="fixture")}, documents={key: doc},
                nodes=nodes, changes=dict(preserved=[], added=[term]), decisions=[], edges=edges)


def sign(view):
    return dict(view, snapshot_id="kbc-" + reader.fingerprint(view)[:24])


class Cohort(unittest.TestCase):
    def test_keys_and_anchors(self):
        rows, anchors, cohort = review.frozen(stub())
        self.assertEqual(len(rows), 424)
        self.assertEqual(Counter(k[:3] for k in cohort), {"gdi": 228, "ogm": 196})
        self.assertEqual(set(anchors), {r[0] for r in review.table("terms.psv")})
        self.assertEqual(len(anchors["rhythm.judge"]), 3)
        self.assertNotEqual(anchors["save.mark"], anchors["retry.stock"])
        self.assertEqual(anchors["save.mark"], anchors["save.restore"])

    def test_no_substitution(self):
        view = stub()
        for replacement in ("gdi:other", view["decisions"][0]["key"]):
            view["decisions"][-1]["key"] = replacement
            with self.assertRaises(ValueError):
                review.frozen(view)

    def test_ledger_duplicate_rejected(self):
        rows = review.table("review.psv")
        rows[-1] = rows[0]
        with patch.object(review, "table", return_value=rows), self.assertRaises(ValueError):
            review.frozen(stub())

    def test_parent_pins_and_isolation(self):
        old = json.loads((ROOT.parent / "v21/receipts.json").read_bytes())
        current = json.loads((ROOT / "receipts.json").read_bytes())
        for prev, new in zip(old, current, strict=True):
            self.assertEqual(prev["snapshot_id"], new["baseline"])
            self.assertEqual(prev["filter_sha256"], new["filter_sha256"])
            self.assertEqual(prev["sources"], new["sources"])
            self.assertEqual("a2z" in new["sources"], new["mode"] == "author")
            self.assertEqual(new["material_keys_sha256"], sha256((ROOT / "material.keys").read_bytes()).hexdigest())

    def test_qualified_inheritance(self):
        statement = "Death restores the last checkpoint."
        self.assertTrue(review.inheritance(statement, statement))
        self.assertTrue(review.inheritance("In Demo, death restores the last checkpoint.", statement))
        for phrase in ["Never: " + statement, statement + " Except here.", "Only a checkpoint icon."]:
            self.assertFalse(review.inheritance(phrase, statement))

    def test_direct_evidence(self):
        labels = {expression: terms for _, terms, expression in review.table("expressions.psv")}
        self.assertEqual(labels["Night caps act as lives for stage retries."], "retry.stock")
        self.assertEqual(labels["Checkpoint beds respawn Tim mid-stage."], "save.mark save.restore")
        self.assertNotIn("Lives or health gates retries on failure.", labels)
        self.assertNotIn("Duck speed increases in later rounds.", labels)
        self.assertNotIn("Low TTK raises stakes on mistakes.", labels)

    def test_invalid_edges_and_ids(self):
        view = sample()
        reader.validate(sign(view))
        bad = deepcopy(view)
        bad["edges"].append(bad["edges"][0])
        with self.assertRaises(ValueError):
            reader.validate(sign(bad))
        bad = deepcopy(view)
        bad["edges"][0]["to"] = "missing@0.1.0"
        with self.assertRaises(ValueError):
            reader.validate(sign(bad))
        bad = deepcopy(view)
        bad["nodes"]["term@0.2.0"] = bad["nodes"]["term@0.1.0"]
        with self.assertRaises(ValueError):
            reader.validate(sign(bad))

    def test_reverse_identity(self):
        graph = reader.Reader(sign(sample()), ROOT)
        outgoing = graph.neighbors(dict(ref="first@0.1.0", direction="out"), 1)
        incoming = graph.neighbors(dict(ref="term@0.1.0", direction="in"), 1)
        self.assertEqual(incoming["total"], 2)
        for key in ("from", "to", "basis", "scope", "revision", "pointer", "reason"):
            self.assertEqual(outgoing["edges"][0][key], incoming["edges"][0][key])
