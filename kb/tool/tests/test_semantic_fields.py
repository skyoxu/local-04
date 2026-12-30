"""Source-only fields, no training or scoring labels in the worker. ADR-0043/0044."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v225"))


class FieldTests(unittest.TestCase):
    def test_neighbor_is_not_evidence(self):
        from fields225 import excerpt, locate
        body = "boss\n  \u73a9\u5bb6\u53d7\u51fb\u540e\u56de\u590d\u751f\u547d\u3002\nmonster"
        q, prompt = excerpt(body, 2, "extract")
        self.assertIn("boss", prompt)
        self.assertIn("monster", prompt)
        self.assertNotEqual(prompt, excerpt(body, 2, "audit")[1])
        fields = locate(q, "boss|\u53d7\u51fb\u540e|\u56de\u590d\u751f\u547d|-")
        self.assertEqual(["nonliteral", [4, 7], [7, 11], None], fields)

    def test_ambiguous_span_and_format_are_not_silently_accepted(self):
        from fields225 import excerpt, locate
        self.assertEqual("ambiguous", locate("aaa", "aa|-|-|-")[0])
        self.assertEqual("nonliteral", locate("x", "enemy|-|-|-")[0])
        with self.assertRaises(ValueError):
            excerpt("one", True, "extract")
        with self.assertRaises(ValueError):
            excerpt("line", 2, "extract")
        with self.assertRaises(ValueError):
            locate("text", "one|two|three")

    def test_strict_span_scoring(self):
        from field_score225 import classify
        self.assertEqual("exact", classify([1, 4], [1, 4]))
        self.assertEqual("covers", classify([0, 5], [1, 4]))
        self.assertEqual("wrong", classify([0, 80], [1, 4]))
        self.assertEqual("unresolved", classify("ambiguous", [1, 4]))
        self.assertEqual("omitted", classify(None, [1, 4]))
        self.assertEqual("extra", classify([1, 4], None))

    def test_role_crossing_is_not_a_strict_hit(self):
        from field_score225 import score_roles
        spans = [[20, 31], [20, 31], [20, 31], None]
        targets = [[27, 29], [20, 23], [29, 31], None]
        verdict = score_roles(spans, targets)
        self.assertEqual(["overlap", "overlap", "overlap", "absent"], list(verdict.values()))

    def test_per_item_prompts_are_bound(self):
        from field_score225 import scores
        from fields225 import canonical
        from hashlib import sha256
        item = {"lang": "en", "sha256": "source"}
        labels = [(item, i, "player", [[0, 6], None, None, None], prompt)
                  for i, prompt in enumerate(("first", "second"), 1)]
        lines = [canonical(dict(task="audit", cpu=1, wall=1, answer="player|-|-|-",
                                prompt=sha256(q.encode()).hexdigest())).encode()
                 for q in ("first", "second")]
        self.assertEqual(2, scores("audit", lines, labels)["counts"]["en"]["exact"])
        for bad in (lines[::-1], lines[:1] * 2):
            with self.assertRaises(ValueError):
                scores("audit", bad, labels)

    def test_replay_rejects_quotes_outside_the_worker_grammar(self):
        from field_score225 import scores
        from fields225 import canonical
        from hashlib import sha256
        source = "a" * 43
        labels = [({"lang": "en", "sha256": "fixture"}, 1, source, [[0, 43], None, None, None], "q")]
        for answer in ("a" * 43 + "|-|-|-", "a|\n-|-|-", "a|\r-|-|-", "a||-|-"):
            row = dict(task="audit", answer=answer, cpu=0, wall=1, prompt=sha256(b"q").hexdigest())
            with self.subTest(answer=answer), self.assertRaisesRegex(ValueError, "bad fields"):
                scores("audit", [canonical(row).encode()], labels)
