"""Boundary cases keep host confirmation without synthesizing a skeleton. ADR-0063."""
import unittest

from local_kb.role_reader import Reader
from local_kb.role_source import roles


class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(roles())

    def test_control_boundaries(self):
        examples = [
            ("在固定位置消耗木材升级建筑。","confirm_fixed_site"),
            ("On a continuous timeline a squad acts within action windows.","confirm_concurrent_clock"),
            ("Write assembly code to brew potions.","confirm_program_recipe"),
            ("Players record a dub, reveal the clip and vote each round.","confirm_dub_vote"),
            ("An adventure costs energy and instantly resolves into an outcome.","confirm_instant_exploration"),
        ]
        for text,question in examples:
            with self.subTest(text=text):
                for expand in (True,False):
                    out = self.reader.read(text,expand)
                    self.assertIn(question,out["retrieval"]["questions"])
                    self.assertTrue(out["retrieval"]["needs_clarification"])
                    self.assertFalse(out["h2_eligible"])
                    z = out["document"]["roles"]
                    self.assertTrue(z["review_only"])
                    self.assertFalse(z["matches"])

    def test_second_showing_has_local_evidence(self):
        text = "Watch the intro -> Choose your role -> Dubbing -> Waiting room -> Reveal -> Voting -> Round results"
        z = self.reader.read(text)["document"]["roles"]
        hit = z["review_only"]["dub_vote"]
        self.assertEqual(next(x["term"] for x in hit["evidence"] if x["slot"]=="show"),"Reveal")

    def test_mixed_time_does_not_create_an_engine_variant(self):
        text = "小队在连续时间轴按行动窗口执行命令。回合开始时按先攻依次行动。"
        x = self.reader.read(text)
        self.assertIn("turn_combat",x["loops"])
        self.assertIn("confirm_concurrent_clock",x["retrieval"]["questions"])
        self.assertNotIn("turn_combat",x["selected_variants"])

    def test_review_does_not_look_in_code_or_refusals(self):
        for text in ("## Technical\nWrite assembly code to brew potions.",
                     "Do not record a dub or vote each round.",
                     "## Core gameplay\n```js\nwrite assembly code to brew potions\n```"):
            self.assertFalse(self.reader.read(text)["document"]["roles"]["review_only"])

    def test_single_ship_title_is_not_army_control(self):
        text = "You are the commander of a ship. Survey the map and jump to the next destination."
        self.assertNotIn("orders",self.reader.read(text)["loops"])
        self.assertIn("orders",self.reader.read(text+" Select units and issue orders to attack.")["loops"])

    def test_pinned_cli(self):
        from .support import cli,parse
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            path = Path(directory)/"gdd.md"
            path.write_bytes(b"\xef\xbb\xbf## Gameplay\r\nDeploy heroes. They fight automatically.")
            def invoke(*args):
                result = cli(*args,root=None,script="mechanic_actions.py")
                self.assertEqual(result.returncode,0,result.stderr)
                return parse(result.stdout)
            a = invoke("infer",str(path))
            self.assertEqual(a,invoke("--edition","1.6.1","review",str(path),"--expand"))
            self.assertIn("auto",a["document"]["roles"]["matches"])
            self.assertEqual(a["inference_version"],"1.6.1")
            self.assertFalse(a["h2_eligible"])
            old = invoke("--edition","1.6.0","infer",str(path))
            self.assertNotIn("roles",old["document"])

    def test_profile_drift_rejected(self):
        from pathlib import Path
        from unittest.mock import patch
        original = Path.read_bytes
        def read(path):
            blob = original(path)
            return blob+b" " if path.as_posix().endswith("roles/rules.json") else blob
        with patch.object(Path,"read_bytes",read):
            with self.assertRaisesRegex(ValueError,"candidate data drift"):
                roles()

    def test_satisfied_guide_does_not_displace_another_hint(self):
        trace = {"chains":{"matches":{"aim_evade":{"guide":"skill-arcade"}}},
                 "roles":{"matches":{"aim_evade":{"guide":"skill-arcade"}},"review_only":{}},
                 "withheld":{},"derived_guides":{}}
        out = {"document":trace,"loops":["aim_evade"],"guides":["bullet-hell","rpg","roguelike"],
               "gaps":[],"ambiguous":{},"hybrid":{"added":{"guides/roguelike":{}}},
               "retrieval":{"questions":[]}}
        self.reader.finish(out)
        self.assertEqual(out["guides"],["bullet-hell","rpg","roguelike"])
        self.assertFalse(trace["chains"].get("replaced_hints"))
