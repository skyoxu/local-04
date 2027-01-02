"""R4 capability boundaries and archived L2 identity. ADR-0040, ADR-0066, ADR-0067, ADR-0068."""
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from kb.capabilities.l2r1 import build, catalog


class CapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tag, cls.graph, _ = catalog.load("v2.14", "author")
        cls.index = catalog.Index(cls.graph)

    def test_two_distinct_capabilities(self):
        for en, zh, slug, target, count in [
            ("Attack range check", "\u653b\u51fb\u8ddd\u79bb\u5224\u5b9a", "strike_range", "combat.range", 8),
            ("Automatic attack", "\u81ea\u52a8\u653b\u51fb", "auto_fire", "attack.auto", 3),
        ]:
            a = self.index.search(en)
            self.assertTrue(a)
            b = self.index.search(zh)
            self.assertTrue(b)
            self.assertEqual(a[0], b[0])
            self.assertEqual(a[0]["ref"], "definition.m:" + slug + "@1.1.0")
            self.assertEqual(a[0]["capabilities"], [target + "@0.1.0"])
            self.assertEqual(a[0]["selected_maps"], count)
            cap = catalog.describe(self.graph, a[0]["capabilities"][0], self.index.targets, self.index.links)
            self.assertTrue(cap["candidate_only"])
            self.assertEqual((cap["title"], cap["zh"]["title"]), (en, zh))
        self.assertNotIn("attack.auto@0.1.0", self.index.links["definition.m:auto_target@1.1.0"])

    def test_only_the_right_instance(self):
        for scope, slug, cap in [
            ("afterglow", "lethal", "terrain.hazard"),
            ("combo_throw_tech", "throw_break", "time.cooldown"),
            ("chroma_bastion", "role_shift", "actor.transform"),
            ("reef_bistro", "station_swing", "motion.body"),
            ("four_of_the_depths", "intent", "threat.cue"),
        ]:
            ref, = (m for m in self.index.targets if "/" + scope + "/" + slug + "@" in m)
            self.assertEqual(self.index.links[ref], {cap + "@0.1.0"})
            self.assertNotIn(cap + "@0.1.0", self.index.links[self.index.targets[ref]])
        self.assertFalse(self.index.links["map.a2z/rainwright/lethal@1.1.0"])
        self.assertNotIn("input.expiry@0.1.0", self.index.links["map.a2z/odd_even_flash/classify@1.1.0"])

    def test_reachability(self):
        pending = [k for k in self.index.titles if k.startswith("definition.m:") and not self.index.links[k]]
        self.assertEqual(len(pending), 54)
        local = [m for m in self.index.targets if m.startswith(("map.a2z/", "map.glb/"))]
        self.assertEqual(len(local), 402)
        missing = [m for m in local if not (self.index.links[m] or self.index.links[self.index.targets[m]])]
        self.assertEqual(len(missing), 57)


    def test_exact_changes_and_archive(self):
        expected = {
            "definition.m:melee_timing": "attack.melee",
            "definition.m:overwatch": "attack.ranged",
            "definition.m:suppression": "combat.status",
            "definition.m:strike_range": "combat.range",
            "map.glb/combo_escort_tow/escort": "motion.route",
            "map.glb/combo_throw_tech/throw_break": "time.cooldown",
            "map.glb/repo_ftl_weapon_charge/weapon_ready": "action.ready",
            "definition.m:dial": "input.sequence",
            "definition.m:halt": "time.freeze",
            "definition.m:stack_drop": "puzzle.piece",
            "definition.m:auto_fire": "attack.auto",
            "map.a2z/chroma_bastion/role_shift": "actor.transform",
            "map.a2z/cloud_cast/hook_set": "time.deadline",
            "map.a2z/fogfall_delivery/route_commit": "strategy.grid",
            "map.a2z/linkbound/party_setup": "strategy.assign",
            "map.a2z/night_shift_rx/type_target": "input.sequence",
            "map.a2z/reef_bistro/station_swing": "motion.body",
            "map.a2z/rooftop_rumble/timed_release": "combat.parry",
            "map.a2z/three_letter_delivery/type_target": "input.sequence",
            "map.a2z/four_of_the_depths/intent": "threat.cue",
            "map.a2z/dh001_echo_gate_guild/party_setup": "strategy.assign",
            "map.a2z/afterglow/lethal": "terrain.hazard",
            "map.a2z/cloud_cast/coins": "resource.spend",
        }
        for mode in build.MODES:
            _, before, old_routes = catalog.load("v2.14", mode, "r3")
            _, after, routes = catalog.load("v2.14", mode, "r4")
            self.assertEqual(old_routes, routes)
            for key in ("documents", "sources", "filter_sha256"):
                self.assertTrue(before[key] == after[key], key)
            for group in ("nodes", "zh"):
                for k, v in before[group].items():
                    self.assertEqual(v, after[group][k], k)
            offset = len(before["edges"])
            self.assertTrue(before["edges"] == after["edges"][:offset])
            edges = after["edges"][offset:]
            nodes = after["nodes"]
            allowed = {k: v for k, v in expected.items() if mode == "author" or
                       k.startswith("map.glb/") or k in {"definition.m:" + slug for slug in
                       ("melee_timing", "suppression", "overwatch", "strike_range")}}
            self.assertEqual(len(edges), len(allowed))
            self.assertEqual({nodes[e["from"]]["id"]: nodes[e["to"]]["id"] for e in edges}, allowed)
            new = {"combat.range@0.1.0"}
            if mode == "author":
                new.add("attack.auto@0.1.0")
            self.assertEqual(nodes.keys() - before["nodes"].keys(), new)
            self.assertEqual(after["zh"].keys() - before["zh"].keys(), {e["to"] for e in edges})
            self.assertEqual(after["statistics"]["capability"], 246 if mode == "author" else 242)
            for e in edges:
                self.assertEqual(e["kind"], "supports")
                self.assertTrue(e["candidate_only"])
                self.assertEqual([e["key"]], nodes[e["from"]]["parents"])
                self.assertTrue(e["basis"].isascii())
                self.assertFalse(e["basis_zh"].isascii())
                self.assertFalse(after["zh"][e["to"]]["summary"].isascii())

    def test_reject_wrong_source_text(self):
        view, _ = build.base("v2.14", "evaluation")
        with patch.object(build, "passage", side_effect=self._change_cue(build.passage)):
            with self.assertRaisesRegex(ValueError, "Evidence mismatch: definition.m:strike_range"):
                build.compile_view(view, build.bilingual(view), "evaluation")

    @staticmethod
    def _change_cue(original):
        def changed(documents, parent, ptr):
            text = original(documents, parent, ptr)
            if "combo_boss/" in parent and ptr == "L28-L30":
                return text.replace("within `attack_range`", "removed")
            return text
        return changed

    def test_cli_support_evidence(self):
        for release in ("r3", "r4"):
            ref = "map.a2z/afterglow/lethal@1.2.0"
            argv = [sys.executable, "-B", "-X", "utf8", catalog.__file__, "--mode", "author",
                    "--version", "v2.14", "--revision", release, "--open", ref]
            data = json.loads(subprocess.check_output(argv, encoding="utf-8"))["result"]
            if release == "r3":
                self.assertNotIn("support_evidence", data)
                self.assertEqual(data["capabilities"], [])
                continue
            edge, = data["support_evidence"]
            self.assertEqual((edge["from"], edge["to"]), (ref, "terrain.hazard@0.1.0"))
            self.assertEqual(edge["pointer"], "L216-L216")
            self.assertTrue(edge["candidate_only"] and edge["basis"] and edge["basis_zh"])
