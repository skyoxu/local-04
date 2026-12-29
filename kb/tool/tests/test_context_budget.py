"""Budget, evidence and reranking boundaries. ADR-0040, ADR-0044, ADR-0045."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v219"))


class IndexStub:
    ids = list(range(100))
    refs = {i: str(i) for i in ids}
    view = dict(mode="author", snapshot_id="pinned", catalog_version="v")
    lex = True

    def __init__(self, agree=False, lang="en"):
        self.calls = []
        self.agree = agree
        self.lang = lang

    def recall(self, q):
        a = 60 if self.calls else 0
        self.calls.append(q)
        lexical = [a, a+1] if self.agree else list(range(30, 60))
        return list(range(a, a+30)), lexical, [], [0.0]*30


class ContextBudget(unittest.TestCase):
    Q = "When the player jumps, enemies attack, allies gain health, collect a shield."

    def test_confident_original_skips_extra_calls(self):
        from budget219 import search
        from context218 import search as old
        index = IndexStub(True)
        self.assertEqual(search(index, self.Q)["decision"], "agreement")
        self.assertEqual(index.calls, [self.Q])
        previous = old(IndexStub(True), self.Q)
        self.assertGreater(len(previous["routes"]), 3)
        current = search(IndexStub(True), self.Q, "local")
        self.assertEqual(previous, {k: current[k] for k in previous})

    def test_ambiguous_evidence_is_literal_bounded_and_language_matched(self):
        from budget219 import search
        for lang, text in [("en", self.Q), ("zh", "\u73a9\u5bb6\u8df3\u8dc3\uff0c\u654c\u4eba\u653b\u51fb\uff0c"
                                              "\u961f\u53cb\u6062\u590d\u751f\u547d\uff0c\u6536\u96c6\u62a4\u76fe")]:
            index = IndexStub(lang=lang)
            row = search(index, text)
            self.assertEqual(len(index.calls), 3)
            self.assertEqual(index.calls, [text[p["start"]:p["end"]] for p in row["routes"]])
            self.assertEqual(row["refs"], [str(i) for i in row["final"]])
            self.assertEqual(row["routes"], search(IndexStub(lang=lang), text, "selective")["routes"])

    def test_do_not_split_exceptions_or_infer_after_refusal(self):
        from budget219 import ARMS, search
        for arm in ARMS:
            index = IndexStub()
            row = search(index, "Version: 2.0", arm)
            self.assertTrue(row["reason"])
            self.assertEqual([index.calls, row["routes"], row["final"], row["refs"]], [[]]*4)
            q = "Do not jump, attack the enemy, collect the shield."
            search(index, q, arm)
            self.assertEqual(index.calls, [q])
        for invalid in ("En", "adaptive ", None, 3):
            with self.assertRaises(ValueError):
                search(IndexStub(), self.Q, invalid)
        for q in ("jump\nattack", "\u73a9\u5bb6\u653b\u51fb", "turn\u2028jump"):
            with self.assertRaises(ValueError):
                search(IndexStub(), q)

    def test_tail_corroboration_cannot_replace_the_leader_or_expand_pool(self):
        from budget219 import rerank
        raw = dict(dense=list(range(30)), lexical=[6, 7, 8, 20], final=list(range(30)))
        part = dict(final=[20, 11, 92], dense=[20, 11], lexical=[20, 92])
        pool = raw["final"][:]
        result = rerank([raw, part], pool)
        self.assertIn(20, result[:10])
        self.assertEqual(result[0], 0)
        self.assertTrue({0, 1, 2, 3, 4, 6, 7, 8}.issubset(result[:10]))
        self.assertCountEqual(result, range(30))
        self.assertEqual(result, rerank([raw, part], pool))
        self.assertEqual(pool, list(range(30)))

    def test_empty_lexical_and_no_displacement_without_support(self):
        from budget219 import rerank
        pool = list(range(30))
        raw = dict(dense=pool, lexical=[], final=pool)
        self.assertEqual(rerank([raw], pool), pool)
        self.assertEqual(rerank([], []), [])

    def test_receipt_rejects_rewritten_routes_and_refs(self):
        from copy import deepcopy
        from budget219 import search
        from score219 import replay

        class Lexical:
            def rank(self, text):
                return list(range(30, 60))

        index = IndexStub()
        row = search(index, self.Q)

        def verify(data):
            replay(data, self.Q, "en", "adaptive", index.ids, index.refs,
                   Lexical(), {i: i for i in index.ids}, {})

        verify(row)
        for field in ("routes", "refs", "picks", "pool", "final"):
            changed = deepcopy(row)
            changed[field].pop()
            with self.assertRaises(ValueError):
                verify(changed)
        for field, value in (("decision", "agreement"), ("reason", "metadata")):
            with self.assertRaises(ValueError):
                verify(dict(row, **{field: value}))

    def test_weak_votes_do_not_accumulate_by_repeating_one_phrase(self):
        from budget219 import rerank
        pool = list(range(30))
        raw = dict(dense=pool, lexical=pool[:3], final=pool)
        clause = dict(dense=[29], lexical=[], final=[29])
        self.assertEqual(rerank([raw, clause], pool), rerank([raw] + [clause]*8, pool))

    def test_frozen_panel_shape_without_private_manuscripts(self):
        from measure219 import manifest
        groups = manifest()["groups"]
        items = groups["fresh"]
        self.assertEqual([r["lang"] for r in items], ["zh"]*12 + ["en"]*12)
        self.assertEqual(sum(map(len, groups.values())), 120)
        for r in items:
            self.assertIn(r["support"], [0, 0.5, 1])
            self.assertEqual(bool(r["target"]), bool(r["support"]))
            self.assertNotEqual(r["line_hash"], r["control_hash"])

    def test_selective_roles_share_one_sentence(self):
        from budget219 import search
        for lang, text, boundary in [
            ("en", "Players attack, enemies retreat. Allies gain health, the gate opens.", "."),
            ("zh", "\u73a9\u5bb6\u653b\u51fb\uff0c\u654c\u4eba\u9003\u8d70\u3002"
                   "\u961f\u53cb\u6062\u590d\u751f\u547d\uff0c\u57ce\u95e8\u5f00\u542f\u3002", "\u3002")
        ]:
            for arm in ("selective", "adaptive"):
                row = search(IndexStub(lang=lang), text, arm)
                extra = row["routes"][1:]
                self.assertGreater(len(extra), 0)
                self.assertEqual(len({text.count(boundary, 0, s["start"]) for s in extra}), 1)

    def test_protect_exceptions_before_spending_extra_budget(self):
        from budget219 import search
        for arm in ("selective", "adaptive"):
            for query in ("All enemies but bosses lose health and drop coins.",
                          "All units apart  from bosses take damage and drop gold.",
                          "Enemies other\tthan bosses lose health and drop coins."):
                index = IndexStub()
                search(index, query, arm)
                self.assertEqual(index.calls, [query])

    def test_cold_refusal_never_loads_the_model(self):
        from unittest.mock import patch
        import budget219 as engine
        for lang, text in (("en", "Version: 2.1"), ("zh", "## \u9879\u76ee\u7b80\u4ecb")):
            with patch.object(engine, "Index", side_effect=AssertionError("loaded model")), \
                    patch("hybrid215.catalog", return_value=(IndexStub.view, [], [])) as catalog:
                row = engine.query_once("author", lang, Path("absent"), text, "adaptive")
                self.assertEqual(row["decision"], "refused")
                self.assertEqual(row["snapshot"], "pinned")
                self.assertFalse(row["routes"])
                catalog.assert_called_once_with("author", lang)
