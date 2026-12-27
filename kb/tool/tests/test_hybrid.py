"""Tests for offline concept projection and conservative fusion. ADR-0057."""
import unittest

if __package__:
    from .support import cli, parse
else:
    from support import cli, parse


class HybridCLI(unittest.TestCase):
    def test_default(self):
        result = cli("list", root=None, script="mechanic_infer.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(parse(result.stdout)["inference_version"], "1.4.0")

    def test_historical_release(self):
        result = cli("--edition", "1.3.0", "list", root=None, script="mechanic_infer.py")
        self.assertEqual(parse(result.stdout)["inference_version"], "1.3.0")


from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from local_kb.concept_index import Index, independent
from local_kb.hybrid import infer
from local_kb.hybrid_source import hybrid, validate
from local_kb.semantic_source import semantic
from local_kb.semantic import infer as baseline
from mechanic_infer import check


class HybridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = hybrid()
        cls.index = Index(cls.data)

    def screen(self, text, mode="hybrid"):
        return infer(self.data, text, self.index, mode)

    def test_bilingual_cross_sentence_with_nonliteral_evidence(self):
        examples = [("The scout vaults. Another ledge awaits beyond the chasm.", "platform_jump"),
                    ("A solitary sentry watches the road. Escape its gaze.", "pursuit"),
                    ("\u6cbf\u9014\u6709\u5c97\u54e8\u3002\u4f60\u8981\u907f\u5f00\u4ed6\u4eec\u3002", "pursuit")]
        for text, expected in examples:
            for control in ("rules", "lexical"):
                self.assertNotIn(expected, self.screen(text, control)["loops"])
            out = self.screen(text)
            self.assertIn(expected, out["loops"])
            info = out["hybrid"]["added"]["items/"+expected]
            self.assertGreater(info["semantic"], 0)
            self.assertGreaterEqual(len(info["axes"]), 2)
            self.assertTrue(out["retrieval"]["needs_clarification"])
            self.assertNotIn("unresolved_loop", out["gaps"])
            self.assertFalse(out["h2_eligible"])
            for evidence, (a, b) in zip(info["evidence"], info["spans"]):
                self.assertEqual(evidence["term"], text[a:b])
            ref = out["references"][expected]
            self.assertEqual(ref, self.data["items"][expected]["ref"])
            self.assertIn(ref, [s["root"] for s in out["suggestions"]])

    def test_negative_boundaries_and_repeated_terms(self):
        for text in ("A guard waits. Avoid falling asleep.",
                     "A weapon is on display. A word is printed on it.",
                     "A brass key on a shelf.", "No leaping over pitfalls.",
                     "A lone sentry. Never sneak past it.", "vault vault vault",
                     "A solitary sentry watches the road.\n\nEscape its gaze.",
                     "A solitary sentry watches the road.\n## Other\nEscape its gaze.",
                     "A pit opens. " + "a "*200 + "The player vaults across it."):
            self.assertFalse(self.screen(text)["loops"], text)
        self.assertFalse(independent(["a.0","a.1"], {"a.0":[(2,6)], "a.1":[(2,6)]}))

    def test_roles_asset_and_origin(self):
        self.assertEqual(len(self.index.docs), 123)
        original = Path.read_bytes
        def guarded(path):
            self.assertFalse(set(path.parts) & {"logs", "artifacts", "assessments", "releases"})
            return original(path)
        with patch.object(Path, "read_bytes", guarded):
            self.assertEqual(hybrid(), self.data)
        for text in ("Pick up scattered coins.", "Combine ingredients into a recipe.",
                     "Earn experience. Spend it on skill points."):
            out = self.screen(text)
            for name in out["loops"]:
                self.assertEqual(self.data["items"][name]["role"], "loop")

    def test_no_rank_loss_and_no_mutation(self):
        old = semantic()
        original = deepcopy(self.data)
        for text in ("Platform jump with proximity attack and growth.",
                     "Survival crafting on a side scrolling field. Craft equipment.",
                     "Grid memory game with card battles.", "Leap across a pit."):
            a, b = baseline(old, text), self.screen(text)
            self.assertEqual(a, self.screen(text, "rules"))
            for k in ("loops", "guides", "related", "suggestions", "pairings"):
                self.assertEqual(a[k], b[k][:len(a[k])])
            self.assertLessEqual(len(b["loops"]), 3)
            self.assertLessEqual(len(b["guides"]), 3)
            self.assertLessEqual(len(b["related"]), 6)
            self.assertEqual(b, self.screen(text))
        self.assertEqual(original, self.data)

    def test_existing_gaps_and_conflicts_remain(self):
        for text in ("Online multiplayer. A scout vaults. Another ledge awaits.",
                     "Memory game on grid or free position. A scout vaults. Another ledge awaits."):
            answer = self.screen(text)
            self.assertTrue(answer["gaps"])
            self.assertFalse(answer["hybrid"]["added"])
            self.assertFalse(answer["pairings"])
        refs = [self.data["items"][n]["ref"] for n in ("platform_jump", "proximity_attack")]
        self.assertEqual(check(self.data, dict(members=refs))["status"], "blocked")

    def test_missing_or_modified_resources(self):
        samples = deepcopy(self.data["prototypes"])
        samples["guides"]["sports"]["zh"] = ""
        with self.assertRaises(ValueError):
            validate(self.data, samples)
        samples["items"].pop("melee")
        with self.assertRaises(ValueError):
            validate(self.data, samples)
        original = Path.read_bytes
        def drift(path):
            value = original(path)
            return value+b" " if path.name == "prototypes.json" else value
        with patch.object(Path, "read_bytes", drift):
            with self.assertRaises(ValueError):
                hybrid()

    def test_phrase_integrity_and_unset_context(self):
        for s in ("The program runs several builds per day.", "Repeated runs and builds.",
                  "The service builds a cache every time it runs."):
            self.assertNotIn("run_build", self.screen(s)["loops"])
        self.assertNotIn("experimental", self.screen("\u6682\u65e0\u4ea4\u4e92\u89c4\u5219\u3002")["guides"])
        for mode in (True, False):
            hits = dict(self.index.search("A fighter defends and spends energy.", mode))
            self.assertNotIn("items/card_battle", hits)
            self.assertNotIn("guides/card-game", hits)
        self.assertTrue(self.index.phrases.search("per run"))
