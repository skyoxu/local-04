"""Independent offline tests for typed retrieval. ADR-0043."""
from collections import defaultdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2] / "capabilities/v23"


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


with patch.dict(sys.modules, reader=module("reader"), senses=module("senses")):
    Index = module("ranking").Index


def index():
    nodes = {}
    for work in ["amber", "zinc"]:
        for slug in ["wire-puzzle", "heat-transfer", "valve-switch"]:
            name = "map." + work + "/" + slug
            aliases = [slug, work, work.title() + " Gameplay Map", slug.replace("-", " ")]
            nodes[name + "@0.1.0"] = dict(id=name, map=work, level="L2", mechanic_slug=slug,
                                          map_type="game", title=slug.replace("-", " "), aliases=aliases,
                                          parents=["m"], summary="In " + work + ", turn the wheels.")
    for name in ("run", "damage_over_time", "hiding", "branching_dialogue"):
        key = "definition.o:" + name
        nodes[key + "@0.1.0"] = dict(id=key, title=name.replace("_", " "), aliases=[name], level="L2",
                                     parents=["d"], summary="Illustrative term only.")
    docs = {"m": {"source": "gdi"}, "d": {"source": "ogm"}}
    return Index(SimpleNamespace(nodes=nodes, view={"documents": docs, "edges": []},
                                 search_terms=defaultdict(list), comparands={}, describe=nodes.get))


class Retrieval(unittest.TestCase):
    def setUp(self):
        self.index = index()

    def lookup(self, text, limit=1, profile="D", source=None):
        return self.index.query(text, "L2", profile, source, limit)

    def test_title_only_is_not_a_mechanism(self):
        for text in ("Amber", "An amber box", "Zinc Gameplay Map", "The mineral is Zinc"):
            self.assertEqual(self.lookup(text)["total"], 0)

    def test_explicit_work_lookup(self):
        answer = self.lookup("work:Zinc", 10)
        self.assertEqual(answer["total"], 3)
        self.assertEqual(answer["comparison"], "insufficient")
        self.assertTrue(all(m["comparison"]["basis"] == "work" for m in answer["matches"]))
        self.assertEqual(self.lookup("work:Zinc", source="ogm")["total"], 0)
        self.assertEqual(self.lookup("work:Zn")["status"], "zero_hit")

    def test_mixed_query_before_cutoff(self):
        answer = self.lookup("Zinc: wire puzzle")
        self.assertEqual(answer["total"], 2)
        self.assertEqual(answer["matches"][0]["node"]["map"], "zinc")
        self.assertEqual(answer["matches"][0]["comparison"]["work"], "zinc")
        self.assertEqual(answer["matches"][0]["matched"], "wire puzzle")
        self.assertEqual(answer["comparison"], "related")

    def test_summary_is_not_an_alias(self):
        self.assertEqual(self.lookup("turn the wheels")["total"], 0)
        self.assertEqual(self.lookup("mechanism:wire puzzle")["total"], 2)

    def test_case_and_phrase_boundaries(self):
        self.assertEqual(self.lookup("RUN")["total"], 0)
        self.assertEqual(self.lookup("mechanism:run")["total"], 1)
        self.assertEqual(self.lookup("wire puzzles")["total"], 0)
        self.assertEqual(self.lookup("definition.o:run")["total"], 1)

    def test_local_polarity(self):
        self.assertEqual(self.lookup("The hero never runs along the road.")["total"], 0)
        result = self.lookup("The hero never runs forward. The rogue hides in a barrel.")
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["matches"][0]["node"]["id"], "definition.o:hiding")
        self.assertEqual(result["matches"][0]["comparison"]["basis"], "behavior")

    def test_evidence_is_bound_to_clause(self):
        self.assertEqual(self.lookup("Damage ends. A counter advances every turn.")["total"], 0)
        self.assertEqual(self.lookup("Acid deals damage per turn.")["total"], 1)
        self.assertEqual(self.lookup("A blue dot flashes every turn.")["total"], 0)

    def test_profile_and_source_filters(self):
        text = "毒液每秒造成伤害"
        self.assertEqual(self.lookup(text, profile="C")["total"], 0)
        self.assertEqual(self.lookup(text)["total"], 1)
        self.assertEqual(self.lookup(text, source="gdi")["total"], 0)

    def test_reader_pins_and_no_external_fixtures(self):
        previous = json.loads((ROOT.parent / "v22/receipts.json").read_bytes())
        pins = json.loads((ROOT / "receipts.json").read_bytes())
        for pin, old in zip(pins, previous, strict=True):
            self.assertEqual(pin["baseline"], old["snapshot_id"])
            self.assertEqual(pin["filter_sha256"], old["filter_sha256"])
            self.assertEqual(pin["sources"], old["sources"])
            self.assertEqual(set(pin["retrieval"]), {"reader.py", "reader23.py", "ranking.py", "senses.py"})
            for file, digest in pin["retrieval"].items():
                self.assertEqual(digest, sha256((ROOT / file).read_bytes()).hexdigest())
            self.assertEqual("a2z" in pin["sources"], pin["mode"] == "author")
