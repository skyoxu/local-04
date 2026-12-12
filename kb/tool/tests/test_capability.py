"""Capability comparison and fixed references, ADR-0033."""
from copy import deepcopy
import json
import unittest

if __package__:
    from .support import TOOL, cli, read
else:
    from support import TOOL, cli, read

from local_kb.kinds.capability import validate

ROOT = TOOL.parent
TEXT = "\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305"


def term(name):
    return read(ROOT / "entries/capability" / name / "0.1.0/entry.json")


class CapabilityTests(unittest.TestCase):
    def query(self, *args):
        result = cli("query", "--kind", "capability", *args, root=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_uac_04_rewrite_precedes_new_rule(self):
        raw = self.query("--text", TEXT)
        self.assertEqual(raw, self.query("--text", TEXT))
        result = json.loads(raw)
        self.assertEqual(result["status"], "multiple")
        self.assertEqual(result["request"]["text"], TEXT)
        rewrite, extra = result["candidates"][:2]
        self.assertEqual(rewrite["id"], "inventory.reject_full")
        self.assertEqual(extra["id"], "inventory.destroy_excess")
        self.assertGreater(rewrite["score"], extra["score"])
        self.assertIn("alias", rewrite["reasons"])
        self.assertNotIn("alias", extra["reasons"])
        self.assertEqual(rewrite["details"]["relation"], "equivalent")
        self.assertEqual(extra["details"]["relation"], "new_rule")
        self.assertIn("\u9500\u6bc1", extra["difference"])
        for item in (rewrite, extra):
            self.assertEqual(item["details"]["original_text"], TEXT)
            self.assertEqual(item["details"]["visual_ref"], "visual.inventory_full@0.1.0")
            self.assertTrue(item["provenance"]["revision"])
            self.assertTrue(item["license"]["attribution"])

    def test_uac_04_no_match_preserves_wording_and_scope(self):
        result = json.loads(self.query("--text", "zzzzmissing", "--filter", "relation=reference"))
        self.assertEqual(result["status"], "zero_hit")
        self.assertEqual(result["request"]["text"], "zzzzmissing")
        self.assertEqual(result["searched_scope"]["filters"], {"relation": ["reference"]})
        self.assertTrue(result["searched_scope"]["catalog_version"])
        self.assertEqual(result["searched_scope"]["scope"], "public")

    def test_public_sources_and_stats(self):
        result = cli("stats", root=ROOT, script="local_kb_admin.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGreaterEqual(json.loads(result.stdout)["counts"]["capability"], 6)
        terms = [term(name) for name in ("inventory.reject_full", "inventory.destroy_excess",
                                         "progress.card_turn", "explore.reveal", "input.sort_side",
                                         "timer.once")]
        self.assertEqual(len({item["provenance"]["source"] for item in terms}), 5)
        for item in terms:
            validate(item)
            self.assertTrue(item["details"]["public_reference"])
            self.assertFalse(item["details"]["project_evidence"])
            self.assertEqual([f["path"] for f in item["files"]], ["body.md"])
        self.assertEqual(term("input.sort_side")["details"]["task"], "bin_bit")
        self.assertIn("No redistribution", term("explore.reveal")["license"]["license"])

    def test_invalid_source_meaning_or_public_reference_is_rejected(self):
        base = term("inventory.destroy_excess")
        for group, key, value in [
                ("details", "behavior", ""), ("details", "difference", " "),
                ("details", "public_reference", False), ("details", "project_evidence", True),
                ("provenance", "revision", "main"), ("provenance", "url", "https://example.org"),
                ("provenance", "url", "https://example.org/?id=/" + base["provenance"]["revision"]),
                ("provenance", "url", "http://example.org/" + base["provenance"]["revision"]),
                ("facets", "relation", "equivalent")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                changed = deepcopy(base)
                changed[group][key] = value
                validate(changed)
        with self.assertRaises(ValueError):
            validate(dict(base, aliases=[TEXT]))
        question = term("input.sort_side")
        del question["details"]["task"]
        with self.assertRaises(ValueError):
            validate(question)
