"""Candidate presentation boundaries and context checks, ADR-0058."""
import unittest

if __package__:
    from .support import cli, parse, TOOL
else:
    from support import cli, parse, TOOL

from local_kb.hybrid import Index, infer
from local_kb.hybrid_source import hybrid
from local_kb.mechanic_review import screen, mask


class CandidateReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = hybrid()
        cls.index = Index(cls.data)

    def review(self, text, expand=True):
        return screen(self.data, text, expand, self.index)

    def test_non_gameplay(self):
        for text in ("A decorative arrow points toward the options menu.",
                     "A shooter icon decorates the menu.",
                     "Use the arrow keys to navigate the settings menu.",
                     "Run the build in debug mode.", "Run the build.",
                     "Run npm to build the project.", "Build and run the project.",
                     "\u83dc\u5355\u4e0a\u7684\u7bad\u5934\u4ec5\u4f5c\u88c5\u9970\u3002",
                     "\u8fd0\u884c\u6784\u5efa\u811a\u672c\u3002"):
            with self.subTest(text=text):
                a = self.review(text)
                self.assertFalse(a["loops"] or a["guides"] or a["pairings"])
                self.assertTrue(a["presentation"]["masked"])
                self.assertFalse(a["h2_eligible"])

    def test_same_sentence_and_controls(self):
        for text, key in [
                ("A menu arrow points left, but the player shoots arrows at enemies.", "projectile"),
                ("Press the left arrow key to jump between platforms.", "platform_jump"),
                ("Run the build. Jump from a platform across a gap.", "platform_jump"),
                ("The player shoots arrows at incoming enemies.", "projectile"),
                ("\u83dc\u5355\u7bad\u5934\u6307\u5411\u53f3\u4fa7\uff0c\u73a9\u5bb6\u8df3\u8dc3\u8de8\u8fc7\u5e73\u53f0\u3002", "platform_jump")]:
            with self.subTest(text=text):
                self.assertIn(key, self.review(text)["loops"])

    def test_review_preserves_offsets_and_folds(self):
        text = "Run the build.\nA solitary sentry watches the road. Escape its gaze."
        a, b = self.review(text, False), self.review(text)
        self.assertFalse(a["loops"] or a["guides"] or a["references"] or a["suggestions"])
        self.assertNotIn("hybrid", a)
        self.assertIn("pursuit", b["loops"])
        self.assertTrue(b["retrieval"]["needs_clarification"])
        self.assertEqual(b["hybrid"]["original_loops"], a["loops"])
        self.assertEqual(len(mask(text)[0]), len(text))
        for hit in b["hybrid"]["added"].values():
            for (start, end), e in zip(hit["spans"], hit["evidence"]):
                self.assertEqual(text[start:end], e["term"])

    def test_historical_result_and_repeat(self):
        text = "A decorative arrow points toward the options menu."
        self.assertIn("projectile", infer(self.data, text, self.index)["loops"])
        self.assertFalse(self.review(text)["loops"])
        self.assertIn("projectile", infer(self.data, text, self.index)["loops"])
        self.assertEqual(mask(text), mask(text))

    def test_review_cli(self):
        path = TOOL.parent/"mechanics/examples/night-crossing.md"
        def call(*args):
            return cli(*args, root=None, script="mechanic_infer.py")
        folded = parse(call("review", str(path)).stdout)
        expanded = parse(call("review", str(path), "--expand").stdout)
        self.assertEqual(folded["presentation"]["view"], "rules")
        self.assertEqual(expanded["presentation"]["view"], "expanded")
        self.assertFalse(folded["guide_refs"] or folded["loops"])
        self.assertIn("stealth", expanded["guide_refs"])
        self.assertNotEqual(call("--edition", "1.3.0", "review", str(path)).returncode, 0)
        self.assertNotEqual(call("infer", str(path), "--expand").returncode, 0)
