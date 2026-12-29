"""Behavior of the opt-in manuscript experiment, ADR-0040/0044/0045."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[2] / "capabilities" / "v221"
sys.path.insert(0, str(HERE))
from ranking221 import sections, reserve, grounded


class ChapterTests(unittest.TestCase):
    def test_table_and_parameter(self):
        text = "## Combat\r\n| Damage | Cost |\r\n|--|--|\r\n| Traps explode | 4 |\r\n"
        text += "\x60zone.delay\x60 = 5 (the barrier expires after five seconds)"
        items, why = sections(text, "en")
        self.assertEqual([4, 5], [r["line"] for r in items])
        self.assertEqual("markup", why[1])
        self.assertEqual(["| Traps explode | 4 |", text.splitlines()[-1]],
                         [text[r["start"]:r["end"]] for r in items])

    def test_weak_with_context(self):
        text = "## \u89c4\u5219\n\u94a5\u5319\u6253\u5f00\u5927\u95e8\u3002\n\u98ce\u666f\u4f18\u7f8e"
        items, why = sections(text, "zh")
        self.assertEqual([2], [r["line"] for r in items])
        self.assertEqual("weak", why[-1])

    def test_technical_hidden_and_cross_language(self):
        text = ("## Rules\n\x60traps.explode\x60\n<!--\n# Secret\nTraps explode\n-->\n"
                "~~~py\nTraps explode\n~~~\nTraps\nexplode\n"
                "\u89d2\u8272\u653b\u51fb\nInstall dependencies before traps explode")
        self.assertEqual([], sections(text, "en")[0])

    def test_equal_ceiling_with_chapters(self):
        text = "## Economy\n" + "".join(f"Player gains {i} health after each attack.\n" for i in range(45))
        text += "## Gate\nKeys open doors.\n## Combat\nTraps explode.\n"
        items, reasons = sections(text, "en")
        self.assertEqual(24, len(items))
        self.assertEqual([48, 50], [r["line"] for r in items[-2:]])
        self.assertEqual(23, reasons.count("budget"))

    def test_bracket_heading_and_prefixed_rule(self):
        from manuscript221 import selections
        for lang, label, text in (("zh", "\u3010\u73a9\u5bb6\u653b\u51fb\u3011",
                                   "\u73a9\u5bb6\u653b\u51fb\u654c\u4eba\u3002"),
                                  ("en", "\u3010Player health\u3011", "Player gains health.")):
            plans, literals = selections(label + "\n" + label + text, lang)
            items, reasons = plans["chapter"]
            self.assertEqual(["markup", "selected"], reasons)
            self.assertEqual([2], [r["line"] for r in items])
            self.assertEqual(label + text, literals["2"])

    def test_chapter_duplicate_and_hidden_header(self):
        text = "Keys open doors.\n<!--\n## Secret\n-->\nKeys open doors.\nTraps explode."
        items, reasons = sections(text, "en")
        self.assertEqual([0, 0], [r["chapter"] for r in items])
        self.assertEqual("duplicate", reasons[4])

    def test_configuration_guard(self):
        text = "\x60spawn.fx\x60 radius: 3\n\x60spawn.fx\x60\nradius\n"
        self.assertEqual([1], [r["line"] for r in sections(text, "en")[0]])

    def test_signed_gain_and_loss(self):
        from compare221 import shift
        a = dict(group="examples", target="example.a", support=1, i=0, rank=30)
        b = dict(a, i=1, rank=0)
        self.assertEqual(dict(gained=[["examples", 1, "example.a", 0, 30]],
                              lost=[["examples", 0, "example.a", 30, 0]]),
                         shift([a, b], [dict(a, rank=0), dict(b, rank=30)], "rank", 30))
        with self.assertRaises(ValueError):
            shift([a], [b], "rank")

    def test_control_denominators(self):
        from compare221 import shift
        a = dict(group="example", target="sample", support=.5, i=0, negative=0)
        b = dict(a, negative=8)
        self.assertFalse(shift([a], [b], "negative")["gained"])
        self.assertEqual(1, len(shift([a], [b], "negative", direct=False)["gained"]))

    def test_aggregation_churn(self):
        from compare221 import documents
        row = dict(lines=1, calls=1, reason="selected", support=1, rank=1)
        result = documents([dict(row, anchor_rank=10, grounded=0),
                            dict(row, anchor_rank=11, grounded=10)])
        self.assertEqual((1, 1), (result["aggregation_loss"], result["aggregation_gain"]))

    def test_inline_code_with_spaces(self):
        text = ("\x60return false\x60\n\x60player gains health\x60\n"
                "\x60return false\x60 when the player attacks.\n")
        items, reasons = sections(text, "en")
        self.assertEqual([3], [r["line"] for r in items])
        self.assertNotIn("selected", reasons[:2])

    def test_worker_rejects_extra_fields(self):
        from worker221 import queries
        self.assertEqual(["hello"], queries(b'["hello"]'))
        for data in (b'[]', b'[{"text":"hello","target":"test"}]', b'{"text":"hello"}'):
            with self.assertRaises(ValueError):
                queries(data)

    def test_standalone_return_is_not_gameplay(self):
        from manuscript221 import selections
        text = "    return false;\nreturn 0;\nreturn true"
        self.assertEqual({}, selections(text, "en")[1])

    def test_tagged_body(self):
        from manuscript221 import selections
        text = ("\u3010\u9677\u9631\u3011\u534a\u5f84\uff1a3\n"
                "\u3010\u7269\u54c1\u3011\u94a5\u5319\u6253\u5f00\u5927\u95e8\u3002\n"
                "\u3010\u6280\u672f\u3011\u5b89\u88c5\u8bf4\u660e \u534a\u5f84\uff1a3")
        plans, literals = selections(text, "zh")
        self.assertEqual(["1", "2"], list(literals))
        self.assertEqual(text.splitlines()[0], literals["1"])
        self.assertEqual([], plans["line"][0])

    def test_quota(self):
        pool = list(range(30))
        for lex in ([], list(range(15)), list(range(60, 80))):
            result = reserve(pool, dict(dense=pool, lexical=lex))
            self.assertEqual(pool[:10], result[:10])
            self.assertEqual(30, len(set(result)))
            self.assertTrue(set(pool[:15]+lex[:10]) <= set(result))
            self.assertEqual(result, reserve(result, dict(dense=pool, lexical=lex)))

    def test_corroboration_and_duplicates(self):
        def line(n):
            return dict(literal=str(n), line=n, final=[str(n), "broad"],
                        routes=[dict(dense=[str(n)], lexical=[str(n)])])
        first = line(1)
        self.assertEqual(grounded([first]), grounded([first, dict(first, line=2)]))
        result = grounded([line(i) for i in range(5)])
        self.assertEqual("0", result[0]["id"])
        self.assertLessEqual(len(result[-1]["lines"]), 3)

    def test_fails_closed(self):
        with self.assertRaises(ValueError):
            sections("Only English", "zh")
        with self.assertRaises(ValueError):
            reserve([1]*30, dict(dense=[], lexical=[]))


class HandoffTests(unittest.TestCase):
    def setUp(self):
        from budget219 import search
        from hybrid215 import BM25
        from manuscript221 import project
        from inputs220 import digest
        from document_score220 import decoder
        from types import SimpleNamespace

        self.text = "Player gains health."
        self.raw = self.text.encode()
        ids = [f"doc-{n}" for n in range(40)]
        docs = ["Other"] * 30 + ["Player"] * 10
        self.view = dict(mode="author", catalog_version="example", snapshot_id="snapshot")
        self.refs = {key: "frozen-" + key for key in ids}
        index = SimpleNamespace(view=self.view, lang="en", refs=self.refs, ids=ids, lex=BM25(docs, "en"))
        index.recall = lambda q: (list(range(30)), index.lex.rank(q), None, [1-i/100 for i in range(30)])
        self.state = decoder(ids, docs, "en")
        self.row = search(index, self.text, "selective")
        self.result = project(self.text, digest(self.raw), "en", self.view, self.refs, {"1": self.row})

    def verify(self, doc):
        from assess221 import checked
        return checked(doc, self.raw, "en", self.view, self.refs, self.state)

    def test_replay_and_ablation(self):
        self.verify(self.result)
        self.assertEqual(1, self.result["calls"])
        for data in self.result["results"].values():
            self.assertEqual([1]*5, [v["calls"] for v in data.values()])
            self.assertEqual("candidate", data["quota"]["status"])
            self.assertEqual([1], data["quota"]["top"][0]["lines"])
            self.assertIn("doc-39", data["quota"]["passages"][0]["final"])
            self.assertNotIn("doc-39", data["line"]["passages"][0]["final"])

        orders = {arm: stages["quota"]["passages"][0]["final"]
                  for arm, stages in self.result["results"].items()}
        self.assertLess(orders["adaptive"].index("doc-35"), orders["selective"].index("doc-35"))
        self.assertEqual(set(orders["adaptive"]), set(orders["selective"]))

    def test_fixed_quota_references(self):
        used = {k for stages in self.result["results"].values() for step in stages.values()
                for part in step["passages"] for k in part["final"]}
        for key in used:
            self.assertEqual(self.refs[key], self.result["bindings"][key])
        self.result["bindings"]["doc-39"] = "stale"
        with self.assertRaises(ValueError):
            self.verify(self.result)

    def test_anchored_trace_matches_document(self):
        from assess221 import checked
        from contrast221 import checked_rows
        from unittest.mock import patch
        from inputs220 import digest
        import json
        from copy import deepcopy
        ids = list(self.refs)
        view = dict(self.view, definitions_zh=list(self.refs.values()),
                    nodes={ref: dict(id=key) for key, ref in self.refs.items()})
        record = json.dumps(dict(query=digest(self.raw), row=self.row)).encode() + b"\n"
        queries = [(("example", i, "line"), self.text) for i in range(152)]
        observed = {}
        with patch("contrast221.cases", return_value=queries), patch("contrast221.emitted", return_value=record*152):
            checked_rows(HERE, "en", HERE, False, view, ids, ["Other"]*30 + ["Player"]*10, {}, observed)
        self.assertIn(self.text, observed)
        changed = deepcopy(self.result)
        changed["records"]["1"]["routes"][0]["similarities"][0] -= .001
        with self.assertRaisesRegex(ValueError, "inconsistent dense input"):
            checked(changed, self.raw, "en", view, self.refs, (*self.state[:3], observed))

    def test_tagged_rule_uses_original_and_replays(self):
        from manuscript221 import project, retrieve
        from hybrid215 import BM25
        from inputs220 import digest
        from document_score220 import decoder
        from assess221 import checked
        from types import SimpleNamespace
        q = "\u3010\u9677\u9631\u3011\u534a\u5f84\uff1a3"
        ids = list(self.refs)
        docs = ["\u534a\u5f84"]*len(ids)
        calls = []
        lex = BM25(docs, "zh")

        def recall(text):
            calls.append(text)
            return list(range(30)), lex.rank(text), None, [1-i/100 for i in range(30)]

        index = SimpleNamespace(view=self.view, lang="zh", refs=self.refs, ids=ids, lex=lex, recall=recall)
        record = retrieve(index, q)
        self.assertEqual([q], calls)
        doc = project(q, digest(q.encode()), "zh", self.view, self.refs, {"1": record})
        state = decoder(ids, docs, "zh")
        checked(doc, q.encode(), "zh", self.view, self.refs, state)
        record["routes"][0]["end"] -= 1
        with self.assertRaises(ValueError):
            checked(doc, q.encode(), "zh", self.view, self.refs, state)

    def test_reject_wrong_scope_or_stale_trace(self):
        for key, value in (("mode", "evaluation"), ("lang", "zh"), ("catalog_version", "old"),
                           ("snapshot", "old"), ("h2_eligible", True), ("records", {})):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify(dict(self.result, **{key: value}))
        self.row["mode"] = "evaluation"
        with self.assertRaises(ValueError):
            self.verify(self.result)

    def test_unresolved_still_has_scope(self):
        from manuscript221 import project
        from inputs220 import digest
        self.raw = b"# Rules"
        result = project(self.raw.decode(), digest(self.raw), "en", self.view, self.refs, {})
        self.verify(result)
        for data in result["results"].values():
            for answer in data.values():
                self.assertEqual(("unresolved", 0, [], []),
                                 (answer["status"], answer["calls"], answer["refs"], answer["top"]))
        with self.assertRaises(ValueError):
            self.verify(dict(result, lang="zh"))

    def test_reject_fabricated_vote_or_offset(self):
        from copy import deepcopy
        for key, value in (("lines", [2]), ("score", 1.5), ("id", "doc-other")):
            changed = deepcopy(self.result)
            changed["results"]["adaptive"]["quota"]["top"][0][key] = value
            with self.assertRaises(ValueError):
                self.verify(changed)
        self.result["results"]["selective"]["chapter"]["passages"][0]["start"] = 2
        with self.assertRaises(ValueError):
            self.verify(self.result)

    def test_reject_repeated_dense_id(self):
        self.row["routes"][0]["dense"][1] = "doc-0"
        with self.assertRaises(ValueError):
            self.verify(self.result)

    def test_reject_missing_receipt_and_modified_stream(self):
        import json
        from tempfile import TemporaryDirectory
        from assess221 import emitted, receipt
        with TemporaryDirectory() as tmp:
            tag = Path(tmp) / "audit"
            tag.with_suffix(".jsonl").write_bytes(b"changed")
            with self.assertRaises(FileNotFoundError):
                emitted(tag, ["example"], False)
            stamp = receipt(["example"], 1800, b"original")
            tag.with_suffix(".exit").write_text(json.dumps(stamp), encoding="utf-8")
            with self.assertRaises(ValueError):
                emitted(tag, ["example"], False)
