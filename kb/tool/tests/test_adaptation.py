"""Variant, routing and regression probes. ADR-0054."""
from copy import deepcopy
import unittest

if __package__:
    from .support import TOOL, cli, parse
else:
    from support import TOOL, cli, parse


from local_kb.adaptation import explicit, infer
from local_kb.adaptation_source import current, validate_variant
from local_kb.depth import SCHEMA
from local_kb.inference_source import prepare
from mechanic_infer import check


class AdaptationCLI(unittest.TestCase):
    def run_cli(self, *args):
        return cli(*args, root=None, script="mechanic_infer.py")

    def test_inventory(self):
        r = self.run_cli("list")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = parse(r.stdout)
        self.assertIn("proximity_attack", data["items"])
        self.assertIn("variant.recall.grid@0.1.0", data["variants"])
        self.assertFalse(data["h2_eligible"])

    def test_replay_and_open(self):
        r = self.run_cli("--edition", "1.0.0", "list")
        original = parse(r.stdout)
        self.assertEqual(len(original["items"]), 64)
        self.assertNotIn("variants", original)
        ref = "variant.recall.grid@0.1.0"
        record = parse(self.run_cli("open", ref).stdout)["record"]
        self.assertEqual(record["base"], original["items"]["recall"])
        self.assertNotEqual(self.run_cli("--edition", "1.0.0", "open", ref).returncode, 0)


class AdaptationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = current()

    def test_preserve_old_and_bind_all(self):
        old = prepare()
        self.assertEqual(len(self.data["items"]), 77)
        self.assertEqual(len(self.data["variants"]), 13)
        self.assertEqual(len(self.data["guides"]), 46)
        for key, item in old["items"].items():
            self.assertEqual(item, self.data["items"][key])
        self.assertEqual(set(self.data["items"]), set(self.data["rules"]["terms"]))
        for ref, v in self.data["variants"].items():
            actual = explicit(self.data, [ref])["items"][v["key"]]
            self.assertEqual(actual["ref"], ref)
            self.assertEqual(actual["profile"], v["profile"])
            self.assertEqual(len(actual["profile"]), 8)
            self.assertNotEqual(v["base"], ref)

    def test_reject_base_drift_and_lost_resource(self):
        schema = parse((TOOL.parent/SCHEMA).read_bytes())
        ref = "variant.waves.graph@0.1.0"
        for field in ("base_sha256", "requires", "conflict", "state"):
            v = deepcopy(self.data["variants"][ref])
            if field == "state":
                v["profile"]["integration"]["state"][-1]["type"] = "String"
            else:
                v[field] = ""
            with self.assertRaises(ValueError):
                validate_variant(ref, v, self.data["items"], schema)

    def test_direct_signals(self):
        for name, text in [
            ("take_away", "Take turns removing one or two tokens."),
            ("companion", "Command a pet to gather ore."),
            ("proximity_attack", "Auto-attack the nearest foe."),
            ("tame", "\u9a6f\u670d\u91ce\u517d"),
            ("zoning", "zoning and regional tax rates"),
            ("autonomy", "autonomous agents pursue their needs"),
            ("excavation", "Excavate a burial site")]:
            out = infer(self.data, text)
            self.assertIn(name, out["loops"])
            self.assertFalse(out["h2_eligible"])
            self.assertNotIn(name, out["gaps"])

    def test_recall_selection_is_per_request(self):
        out = infer(self.data, "\u7f51\u683c\u8bb0\u5fc6")
        ref = "variant.recall.grid@0.1.0"
        self.assertEqual(out["references"]["recall"], ref)
        self.assertEqual(out["suggestions"][0]["root"], ref)
        self.assertIn("recall_cells", [s["name"] for s in
                      out["suggestions"][0]["lifecycle"][ref]["slots"]])
        self.assertIn(ref, out["conditions"])
        for text in ("Memory puzzle", "Memory puzzle without grid or free position"):
            self.assertFalse(infer(self.data, text)["selected_variants"])
        self.assertEqual(self.data["items"]["recall"]["profile"]["space"]["topology"], "slots")

    def test_ambiguous_topology_and_unsupported(self):
        for text in ["Recall on grid or at free positions", "Survival crafting side view on grid",
                     "Deduction with a directed graph or a tile board"]:
            out = infer(self.data, text)
            self.assertTrue(out["ambiguous"])
            self.assertEqual(out["status"], "partial")
            self.assertFalse(out["suggestions"][0]["initialize"])
            self.assertFalse(out["references"].keys() & out["ambiguous"].keys())
        for text in ["Recall game with netcode", "Recall using virtual reality"]:
            self.assertEqual(infer(self.data, text)["status"], "partial")
        self.assertNotIn("tame", infer(self.data, "Without taming")["loops"])

    def test_explicit_identity_and_ports(self):
        grid = "variant.recall.grid@0.1.0"
        for wrong in ["variant.recall.grid@0.2.0", "variant.recall.field@0.1.0",
                      self.data["items"]["recall"]["ref"], grid]:
            with self.assertRaises(ValueError):
                check(self.data, {"members": [grid, wrong]})
        with self.assertRaises(ValueError):
            check(self.data, {"members": [grid], "bindings":{"recall":{"inputs":{"choose":"a"}}}})
        members = ["skeleton.excavation@0.6.0", "variant.equipment.tools@0.1.0"]
        out = check(self.data, {"members": members})
        self.assertEqual(out["status"], "review")
        self.assertIn(members[1], out["conditions"])
        for kind, port, target in [("inputs", "choose_tool", "apply_tool"),
                                   ("slots", "tool_grades", "excavation.excavation_rules")]:
            bad = check(self.data, {"members": members, "bindings":{"equipment":{kind:{port:target}}}})
            self.assertEqual(bad["status"], "blocked")
            self.assertFalse(bad["initialize"])

    def test_policy_requires_host_and_distinct_states(self):
        refs = [self.data["items"][n]["ref"] for n in ["zoning", "autonomy"]]
        out = check(self.data, {"members":refs})
        self.assertEqual(out["policy_route"]["destination"], "policy_revision")
        self.assertEqual(out["policy_route"]["reject"], "stale_revision")
        self.assertIn(refs[1], out["needs_adapter"])
        self.assertEqual(out["status"], "review")
        self.assertNotIn("policy_route", check(self.data, {"members":refs[:1]}))

    def test_support_must_have_evidence(self):
        for root, support, phrase in [
                ("Typing game", "triage", "triage"),
                ("Platform jump", "paint", "paint tank"),
                ("Platform jump", "light_shadow", "shadow becomes a platform"),
                ("Grappling", "collect", "collectible pickup")]:
            self.assertNotIn(support, infer(self.data, root)["related"])
            out = infer(self.data, root + " with " + phrase)
            self.assertIn(support, out["related"])
            self.assertIn(support, out["evidence"])

    def test_display_sizing_is_not_board_input(self):
        out = infer(self.data, "Memory game. Three panels. Reference tile grid 40 px.")
        self.assertFalse(out["selected_variants"])
        out = infer(self.data, "Survival crafting in continuous field. World grid: 1 tile = 32 px.")
        self.assertIn("survival_cycle", out["selected_variants"])
        self.assertFalse(out["ambiguous"])

    def test_grappling_action_guide_survives_secondary(self):
        text = "Grappling-hook action with collectible pickup, rhythm minigame and taming."
        self.assertIn("action-platformer", infer(self.data, text)["guides"])

    def test_same_tie_break_across_worker_boundary(self):
        from local_kb.contracts import canonical
        text = "Adventure with grappling, collectible pickup, rhythm and taming."
        self.assertEqual(infer(self.data, text), infer(parse(canonical(self.data)), text))
