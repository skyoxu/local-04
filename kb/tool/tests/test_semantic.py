"""Grounded recognition and replay isolation. ADR-0056."""
import unittest

if __package__:
    from .support import cli, parse
else:
    from support import cli, parse


class RetrievalCLI(unittest.TestCase):
    def test_default(self):
        result = cli("--edition", "1.3.0", "list", root=None, script="mechanic_infer.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(parse(result.stdout)["inference_version"], "1.3.0")

    def test_prior_interface(self):
        result = cli("--edition", "1.2.0", "list", root=None, script="mechanic_infer.py")
        self.assertEqual(parse(result.stdout)["inference_version"], "1.2.0")


from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from local_kb.semantic_source import semantic, validate
from local_kb.semantic import infer, recognize
from local_kb.pairing_source import latest
from local_kb.pairing import infer as prior


class SemanticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = semantic()

    def test_bilingual_action_rules(self):
        self.assertEqual(len(self.data["signals"]), 77)
        for key, rules in self.data["signals"].items():
            self.assertEqual({r[0][0].isascii() for r in rules}, {True, False}, key)
            for rule in rules:
                sample = " ".join(options[0] for options in rule)
                self.assertIn(key, recognize(self.data, sample), key)

    def test_short_queries(self):
        samples = {"Leap over pits to reach a ledge.": "platform_jump",
                   "Flank a squad on a hex grid each turn.": "tactics",
                   "Steer the kart into a tight corner.": "vehicle",
                   "Tap along to the music.": "beat_window",
                   "Strike back with a sword.": "melee",
                   "Release at the right moment.": "timing",
                   "Avoid sentries and guards.": "pursuit",
                   "\u907f\u5f00\u5c97\u54e8\u548c\u5de1\u903b\u5b88\u536b": "pursuit",
                   "\u6309\u4e0b\u6309\u952e\u8e29\u51c6\u8282\u62cd": "beat_window"}
        for text, name in samples.items():
            answer = infer(self.data, text)
            self.assertIn(name, answer["loops"], text)
            self.assertIn(name, answer["retrieval"]["signals"])
            self.assertIn(name, answer["references"])
            self.assertFalse(answer["h2_eligible"])

    def test_negation_and_independent_clauses(self):
        for text in ("Cannot fight with swords", "No leaps across gaps.",
                     "The guard waits. Avoid the rain.", "\u4e0d\u80fd\u8df3\u8dc3"):
            self.assertFalse(infer(self.data, text)["loops"], text)
        out = infer(self.data, "\u4e0d\u9700\u8981\u8df3\u8dc3\uff0c\u8eb2\u8fc7\u5de1\u903b\u5b88\u536b")
        self.assertIn("pursuit", out["loops"])
        self.assertNotIn("platform_jump", out["loops"])
        self.assertNotIn("platform_jump", recognize(self.data, "Leap " + ("x"*115) + " over a pit"))

    def test_ambiguous_short_text(self):
        out = infer(self.data, "A brass key and a ladder.")
        self.assertEqual(out["status"], "unresolved")
        self.assertTrue(out["retrieval"]["questions"])
        self.assertFalse(out["pairings"])
        self.assertFalse(recognize(self.data, "A sword and a pit."))

    def test_support_and_gaps(self):
        out = infer(self.data, "Pick up coins.")
        self.assertIn("collect", out["related"])
        self.assertNotIn("collect", out["loops"])
        out = infer(self.data, "Leap over gaps. Online multiplayer.")
        self.assertIn("network_authority", out["gaps"])
        self.assertFalse(out["pairings"])
        self.assertFalse(out["suggestions"][0]["initialize"])

    def test_previous_replay_and_isolation(self):
        old = latest()
        doc = "Platform jump with proximity attack.\n" + "detail "*280
        self.assertEqual(prior(old, doc), infer(old, doc))
        result = infer(self.data, doc)
        self.assertEqual(result.pop("retrieval")["mode"], "established")
        self.assertEqual(prior(old, doc), result)
        original = Path.read_bytes
        def guarded(path):
            self.assertFalse({"assessments","logs","artifacts","releases"} & set(path.parts))
            return original(path)
        with patch.object(Path, "read_bytes", guarded):
            self.assertEqual(len(semantic()["items"]), 77)

    def test_incomplete_long_document(self):
        text = "Leap across a pit.\n" + "detail "*280
        answer = infer(self.data, text)
        self.assertEqual(answer["retrieval"]["mode"], "fallback")
        self.assertIn("platform_jump", answer["loops"])

    def test_no_shadow_or_unsafe_target(self):
        data = self.data
        for name in ("bad", "collect"):
            with self.assertRaises(ValueError):
                validate(data, data["signals"], {name: ["sports"]})
        bad = deepcopy(data["signals"])
        bad["melee"] = [[["sword"]]]
        with self.assertRaises(ValueError):
            validate(data, bad, {})
