"""Checks for direct control, local outcomes and misleading lexical cues. ADR-0065."""
import unittest
import io
import json
import sys
from unittest.mock import patch
from pathlib import Path

import mechanic_evidence as cli
import mechanic_scope as previous

from local_kb.evidence_reader import Reader
from local_kb.evidence_source import evidence


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(evidence())

    def assert_result(self,text,key,absent=()):
        for expand in (False,True):
            with self.subTest(text=text,expand=expand):
                out = self.reader.read("# Core gameplay\n"+text,expand)
                if key:
                    self.assertIn(key,out["loops"])
                for bad in absent:
                    self.assertNotIn(bad,out["loops"])
                    self.assertNotIn(bad,out["references"])
                    self.assertNotIn(bad,out["related"])
                    self.assertNotIn(bad,out["document"]["promoted"])
                self.assertFalse(out["h2_eligible"])

    def test_round_and_soundtrack(self):
        self.assert_result("The game plays a soundtrack. The round ends when enemies disappear.",
                           None,["turn_combat","beat_window"])
        self.assert_result("The player draws lines to claim territory. The round ends when enemies disappear.",
                           "draw_path",["turn_combat"])
        self.assert_result("\u73a9\u5bb6\u753b\u7ebf\u5708\u51fa\u533a\u57df\u4ee5\u5360\u9886\u5730\u76d8\u3002","draw_path")

    def test_positive_controls(self):
        self.assert_result("Turn-based combat. Each enemy acts according to initiative.","turn_combat")
        self.assert_result("Press buttons on the beat to hit notes in rhythm.","beat_window")
        self.assert_result("\u9a7e\u9a76\u8d5b\u8f66\u8e29\u6cb9\u95e8\u5e76\u63a7\u5236\u8f6c\u5411\u3002","vehicle")
        self.assert_result("Idle miners generate gold per minute.","production")

    def test_entities(self):
        self.assert_result("A hungry villager with low energy will seek food to recover.","autonomy")
        self.assert_result("\u5c45\u6c11\u9965\u997f\u65f6\u4e3b\u52a8\u5bfb\u627e\u98df\u7269\u6062\u590d\u4f53\u529b\u3002","autonomy")

    def test_ship_and_scene(self):
        self.assert_result("Fly the ship. Steer and manage speed, then dock.","vehicle")
        self.assert_result("\u73a9\u5bb6\u9a7e\u9a76\u98de\u8239\uff0c\u63a7\u5236\u822a\u5411\u4e0e\u901f\u5ea6\uff0c\u9760\u8fd1\u7a7a\u95f4\u7ad9\u505c\u9760\u3002","vehicle")
        self.assert_result("The boss uses control and multi-plane attacks.",None,["vehicle"])

    def test_driver(self):
        self.assert_result("The enemy flies the ship, steers and then docks.",None,["vehicle"])
        self.assert_result("The player flies the ship, steers and then docks.","vehicle")
        self.assert_result("The player draws a line to connect two dots.","draw_path")

    def test_automatic(self):
        self.assert_result("Genre: idle game.\nThe hero is fully autonomous and will pathfind, attack and loot.",
                           "auto",["production"])
        self.assert_result("\u82f1\u96c4\u81ea\u4e3b\u5bfb\u8def\uff0c\u653b\u51fb\u654c\u4eba\uff0c\u62fe\u53d6\u6218\u5229\u54c1\u3002","auto")

    def test_incidental_rates_and_synchronization(self):
        self.assert_result("Genre: idle game. The hero automatically fights, explores and loots.\n"
                           "Stats: attacks per second.","auto",["production"])
        self.assert_result("Press the attack button to trigger combos by timing (rhythm-based).\n"
                           "Keep documentation in sync with code.","melee",["beat_window"])

    def test_hybrid_references(self):
        out = self.reader.read("The round ends when enemies disappear. The player draws lines to claim territory.")
        self.assertNotIn("items/turn_combat",out["hybrid"]["added"])
        self.assertNotIn("party-rpg",out["guide_refs"])

    def test_battle(self):
        self.assert_result("\u56de\u5408\u5236\u6218\u6597\uff0c\u6309\u89d2\u8272\u901f\u5ea6\u6392\u5e8f\uff0c\u786e\u5b9a\u884c\u52a8\u987a\u5e8f\u3002","turn_combat")
        self.assert_result("Press the attack button to chain melee combos.","melee")

    def test_state_change(self):
        self.assert_result("\u540c\u8272\u68cb\u5b50\u963b\u6321\uff0c\u5f02\u8272\u68cb\u5b50\u5408\u5e76\u6d88\u5931\u3002","constraints")
        self.assert_result("\u73a9\u5bb6\u5728\u7a7a\u5730\u79cd\u4e0b\u79cd\u5b50\uff0c\u4f5c\u7269\u9010\u6e10\u6210\u719f\u540e\u6536\u83b7\u3002","production")

    def test_no_evidence_bridging(self):
        for text in ("Fly the ship.\n## Settings\nSteer and manage speed.",
                     "The trailer shows a player flying the ship and steering.",
                     "Do not fly the ship or manage speed.",
                     "```python\nfly the ship and manage speed\n```"):
            out = self.reader.read(text)
            self.assertNotIn("vehicle",out["document"]["roles"]["matches"])

    def test_hard_constraint(self):
        out = self.reader.read("Virtual reality required. Fly the ship, steer and dock.")
        self.assertIn("vr",out["gaps"])
        self.assertFalse(out["pairings"] or out.get("hybrid",{}).get("added"))
        self.assertFalse(any(q["settlement"] or q["initialize"] or q["destroy"]
                             for q in out["suggestions"]))

    def test_resolution_question_survives_rejection(self):
        text = ("## Core gameplay\nThe round ends when enemies disappear.\n"
                "Gather food and manage hunger in an open world or on a node map.")
        for expand in (False,True):
            out = self.reader.read(text,expand)
            self.assertIn("survival_cycle",out["document"]["withheld"])
            self.assertIn("resolve_constraints",out["retrieval"]["questions"])
            self.assertIn("turn_combat",out["document"]["precision"]["rejected"])
            self.assertNotIn("turn_combat",out["references"])
            self.assertNotIn("turn_combat",out["loops"]+out["related"])
            self.assertFalse(out["pairings"] or out["suggestions"])
            self.assertEqual(out["status"],"unresolved")

    def test_priority_and_optional(self):
        pitch = "## Core gameplay\nBuy goods and sell them for profit. Move goods from station to station.\n"
        control = "Fly the ship, steer and manage speed, then dock."
        for expand in (False,True):
            out = self.reader.read(pitch+"## Items\n| Controls | "+control+" |",expand)
            self.assertIn("vehicle",out["loops"])
            self.assertEqual(out["document"]["precision"]["retained"]["vehicle"],dict(before=7,after=11))
            optional = self.reader.read(pitch+"## Optional features\n"+control,expand)
            self.assertNotIn("vehicle",optional["document"]["precision"]["retained"])

    def test_strong_proof_survives(self):
        self.assert_result("The round ends when enemies disappear. Turn-based combat spends action points.",
                           "turn_combat")
        self.assert_result("Press the attack button to trigger combos by timing. Press on the beat to hit notes.",
                           "beat_window")
        self.assert_result("The hero automatically fights and explores. Idle income is 10 coins per minute.",
                           "production")

    def test_compact_prior_has_original_coordinates(self):
        for sep in (" ", "    ", "\r\n"):
            text = "## Core gameplay\r\nThe"+sep+"Round ends when ENEMIES disappear."
            for expand in (False,True):
                out = self.reader.read(text,expand)
                case = out["document"]["precision"]["rejected"]["turn_combat"]
                for item in case["evidence"]:
                    self.assertTrue(text.startswith(item["term"],item["offset"]))
                self.assertNotIn("turn_combat",out["references"])

    def test_manual_locomotion_does_not_create_an_auto_battler(self):
        for text in ("\u9009\u89d2\u8272 \u2192 \u8fdb\u5165\u573a\u666f \u2192 \u81ea\u52a8\u653b\u51fb + \u624b\u52a8\u79fb\u52a8",
                     "The hero attacks automatically but the player moves manually.",
                     "The hero automatically attacks with manual movement.",
                     "The hero moves manually and automatically attacks."):
            out = self.reader.read("## Core gameplay\n"+text)
            self.assertNotIn("auto",out["document"]["precision"]["supported"])
            self.assertNotIn("auto",out["loops"])

    def test_assistance_is_not_primary_automation(self):
        for text in ("\u5355\u4f4d\u81ea\u52a8\u79fb\u52a8\u5e76\u653b\u51fb\u654c\u4eba\uff0c\u4f5c\u4e3a\u652f\u63f4\u5355\u4f4d\u534f\u52a9\u6218\u6597\u3002",
                     "\u6218\u6597\u53c2\u4e0e\uff1a\u4e0d\u53c2\u4e0e\u3002\u79fb\u52a8\u5b8c\u6210\u540e\uff0c\u5355\u4f4d\u72b6\u6001\u81ea\u52a8\u8f6c\u6362\u3002"):
            out = self.reader.read("## Core gameplay\n"+text)
            self.assertNotIn("auto",out["document"]["precision"]["supported"])

    def test_fighting_guide_is_independent_of_turn_order(self):
        text = "Three rounds against your opponent. Use normals, specials and a super meter."
        out = self.reader.read(text)
        self.assertNotIn("turn_combat",out["loops"])
        self.assertIn("fighting",out["guides"])
        mark = out["document"]["precision"]["guide_support"]["fighting"]
        self.assertTrue(text.startswith(mark["term"],mark["offset"]))
        weak = self.reader.read("The opponent wins three rounds.")
        self.assertNotIn("turn_combat",weak["loops"])
        self.assertNotIn("fighting",weak["guides"])

    def test_legacy_actor_paths(self):
        for text in ("In a cutscene, the player steers the ship and docks.",
                     "The trailer shows a player flying the ship and steering.",
                     "The enemy flies the ship, steers and then docks. The player watches."):
            self.assert_result(text,None,["vehicle"])
        for text in ("\u9009\u62e9\u89d2\u8272 \u2192 \u8fdb\u5165\u573a\u666f \u2192 \u81ea\u52a8\u653b\u51fb + \u624b\u52a8\u79fb\u52a8",
                     "Choose a hero who moves manually and attacks automatically."):
            self.assert_result(text,None,["auto"])

    def test_repeated_and_negative(self):
        start = "The round ends when enemies disappear."
        for tail in (" No turn-based combat."," There are no action points.","\n"+start):
            self.assert_result(start+tail,None,["turn_combat"])
            out = self.reader.read(start+tail)
            self.assertNotIn("party-rpg",out["guide_refs"])
        self.assert_result("A soundtrack plays.\n## Technical settings\nTempo set to 90 BPM.",
                           None,["beat_window"])
        self.assert_result("Genre: idle game.\nChoose a hero who automatically attacks and explores.",
                           "auto",["production"])
        self.assert_result("## Overview\nGenre: Idle game.\nThe hero automatically fights, explores and loots.\n"
                           "Idle game.","auto",["production"])

    def test_contextual_words(self):
        self.assert_result("Trace a line to connect two dots.","draw_path")
        self.assert_result("\u540c\u8272\u68cb\u5b50\u65e0\u6cd5\u79fb\u52a8\uff0c\u5f02\u8272\u68cb\u5b50\u5408\u5e76\u6d88\u5931\u3002","constraints")
        for text in ("Log: trace a line to connect two dots.","Never trace a line to connect two dots.",
                     "\u4e0d\u652f\u6301\u540c\u8272\u68cb\u5b50\u65e0\u6cd5\u79fb\u52a8\uff0c\u5f02\u8272\u68cb\u5b50\u5408\u5e76\u6d88\u5931\u3002"):
            out = self.reader.read(text)
            self.assertFalse(out["document"]["precision"]["supported"])

    def test_direct_controls_require_four_roles(self):
        for expand in (False,True):
            out = self.reader.read("You directly pilot the ship from the cockpit.",expand)
            matches = out["document"]["roles"]["matches"]
            self.assertEqual(out["document"]["precision"]["supported"]["vehicle"],"direct_flight")
            self.assertEqual({e["slot"] for e in matches["vehicle"]["evidence"]},
                             {"actor","body","control","view"})
            self.assertIn("vehicle",out["references"])
            for text in ("You directly pilot the ship.","Enemies directly pilot the ship from the cockpit."):
                out = self.reader.read(text,expand)
                self.assertNotIn("vehicle",out["document"]["precision"]["supported"])

    def test_entrypoint_and_old_view(self):
        path = Path(__file__).resolve().parents[2]/"mechanics/examples/late-controls.md"
        def command(*args):
            output = io.TextIOWrapper(io.BytesIO(),encoding="utf-8")
            with output,patch.object(sys,"stdout",output),patch.object(sys,"argv",["reader",*args]):
                cli.main()
                return json.loads(output.buffer.getvalue())
        folded = command("review",str(path))
        expanded = command("review",str(path),"--expand")
        self.assertEqual(folded["presentation"]["view"],"rules")
        self.assertEqual(expanded["presentation"]["view"],"expanded")
        self.assertEqual(expanded,command("infer",str(path)))
        for item in (folded,expanded):
            self.assertEqual(item["inference_version"],"1.6.3")
            self.assertEqual(item["inference_sha256"],self.reader.data["inference_sha256"])
            self.assertFalse(item["h2_eligible"])
        with patch.object(previous,"execute",wraps=previous.execute) as old:
            legacy = command("--edition","1.6.2","infer",str(path))
            old.assert_called_once()
        self.assertEqual(legacy["inference_version"],"1.6.2")
        self.assertEqual(legacy["loops"],previous.execute(old.call_args.args[0])["loops"])

    def test_player_decision_is_not_autonomy(self):
        self.assert_result("When hungry, you actively seek food.",None,["autonomy"])
        self.assert_result("\u73a9\u5bb6\u9965\u997f\u65f6\u4e3b\u52a8\u5bfb\u627e\u98df\u7269\u3002",None,["autonomy"])
