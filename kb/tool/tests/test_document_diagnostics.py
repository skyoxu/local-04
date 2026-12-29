"""Diagnostic boundaries for the offline runs. ADR-0040/0044/0045/0065."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v220"))


class Boundaries(unittest.TestCase):
    def test_alternative_does_not_hide_intrusion(self):
        from axes220 import contrast
        self.assertEqual(contrast(["b", "a"], {"a"}, {"b"}), (True, True, False))
        self.assertEqual(contrast([], {"a"}, {"b"}), (False, False, True))
        self.assertEqual(contrast(["b"]*10 + ["a"], {"a"}, {"b"}), (False, True, False))
        with self.assertRaises(ValueError):
            contrast(["a"], {"a"}, {"a", "b"})

    def test_stage_uses_best_branch_and_keeps_30(self):
        from axes220 import stage
        raw = dict(dense=30, lexical=0, fused=0)
        extra = dict(dense=1, lexical=0, fused=1)
        self.assertEqual(stage(0, [raw]), "route_fusion")
        self.assertEqual(stage(0, [raw, extra]), "merge")
        self.assertEqual(stage(0, [extra, raw]), "merge")
        self.assertEqual(stage(0, [dict(dense=31, lexical=0, fused=0)]), "cutoff")
        self.assertEqual(stage(30, [extra]), "tail")
        self.assertEqual(stage(10, [extra]), "hit")
        self.assertEqual(stage(0, []), "refused")

    def test_tie_at_depth_and_missing_lexical(self):
        from axes220 import lexical_order
        from hybrid215 import BM25
        bm = BM25(["attack"]*31 + ["poison"], "en")
        order = lexical_order(bm, "attack")
        self.assertEqual(order, list(range(31)))
        self.assertEqual(bm.rank("attack"), order[:30])
        self.assertEqual(lexical_order(bm, "heal"), [])

    def test_coverage_and_end_of_document(self):
        from whole220 import pick
        rows = ["Player gains " + str(i) + " points." for i in range(100)]
        text = "\r\n".join(rows)
        selected, reasons = pick(text, "en")
        self.assertEqual(len(selected), 24)
        self.assertEqual(reasons.count("budget"), 76)
        self.assertTrue(any(x["line"] > 80 for x in selected))
        for item in selected:
            self.assertEqual(text[item["start"]:item["end"]], rows[item["line"]-1])

    def test_boundaries_are_accounted_for(self):
        from whole220 import pick
        text = ("# Player jumps\n" + "x"*1025 + "\n~~~x\nPlayer jumps.\n~~~\n"
                "\u73a9\u5bb6\u8df3\u8dc3\n  Player gains health.\n")
        selected, reasons = pick(text, "en")
        self.assertEqual([v["line"] for v in selected], [7])
        self.assertEqual(reasons[1], "length")
        self.assertEqual(reasons[3], "code")
        self.assertEqual(reasons[5], "language")
        with self.assertRaises(ValueError):
            pick("\u73a9\u5bb6\u8df3\u8dc3", "en")

    def test_distinct_positions_and_exact_anchor(self):
        from whole220 import pick
        from document_score220 import anchor
        text = " Player gains health.\r\n\r\nPlayer gains health."
        rows, _ = pick(text, "en")
        self.assertEqual(anchor(text, 3), (25, 45))
        self.assertEqual(len(rows), 2)
        self.assertEqual((rows[1]["start"], rows[1]["end"]), anchor(text, 3))
        self.assertNotEqual((rows[0]["start"], rows[0]["end"]), anchor(text, 3))

    def test_reader_must_acknowledge_length_and_mode(self):
        from native220 import check_native
        data = dict(document={"scanned": 17}, inference_version="1.6.3",
                    h2_eligible=False, status="review",
                    presentation=dict(view="rules", confirmation_required=True))
        check_native(data, 17, False, 0)
        for length, expanded, code in ((18, False, 0), (17, True, 0), (17, False, 2)):
            with self.assertRaises(ValueError):
                check_native(data, length, expanded, code)

    def test_duplicating_a_sentence_cannot_outvote_another(self):
        from whole220 import combine
        rows = [dict(line=1, literal="a", final=["X", "Y"]),
                dict(line=3, literal="b", final=["Y", "X"])]
        self.assertEqual(combine(rows), combine(rows + [dict(rows[0], line=7)]))
        self.assertEqual(combine(rows)[0]["lines"], [1, 3])

    def test_exact_evidence_not_another_occurrence(self):
        from document_score220 import evaluate
        from unittest.mock import patch
        text = "Gain health.\r\nGain health."
        item = dict(i=5, lang="en", support=1, target="a", line=2)
        passage = dict(start=0, end=12, line=1, final=["hit"])
        data = dict(top=[dict(id="hit", lines=[1])], passages=[passage])
        with patch("document_score220.prior.line_at", return_value=("Gain health.", 0)):
            result = evaluate("set", item, data, text, ["selected", "budget"], {"a": {"hit"}})
        self.assertEqual([result[k] for k in ("rank", "grounded", "anchor_rank")], [1, 0, 0])

    def test_whole_file_rejects_empty_corruption_and_excess(self):
        from whole220 import read_file, MAX_BYTES
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.md"
            for raw in (b"", b"\0abc", b"\xff", b"A"*(MAX_BYTES+1)):
                path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    read_file(path)
            path.write_bytes(b"\xef\xbb\xbfPlayer jumps.\r\n")
            self.assertEqual(read_file(path)[0], "Player jumps.\r\n")

    def test_reject_spoofed_first_thirty(self):
        from axes220 import branch
        from unittest.mock import patch
        raw = dict(kind="original", start=0, end=4, dense=list(range(30)), similarities=[0.4]*30,
                   lexical=[], final=list(range(30)))
        with patch("axes220.uncut", return_value=(list(range(31)), [], [0.4]*30)):
            self.assertEqual(branch(None, "jump", raw, {30}, {})["dense"], 31)
            raw["dense"][-1] = 30
            with self.assertRaises(ValueError):
                branch(None, "jump", raw, {30}, {})

    def test_deny_wrong_identity_on_an_empty_review(self):
        from document_score220 import check_output
        from hashlib import sha256
        from unittest.mock import patch
        raw = b"# Title"
        view = dict(mode="author", snapshot_id="pinned", catalog_version="v")
        row = dict(sha256=sha256(raw).hexdigest(), characters=7, lines=1, counts={"markup": 1},
                   lang="en", arm="adaptive", mode="author", snapshot="pinned", h2_eligible=False,
                   catalog_version="v", status="unresolved", top=[], passages=[], refs=[])
        with patch("document_score220.source", return_value=raw):
            check_output({}, row, "en", "adaptive", view, {})
            for delta in ({"mode": "evaluation"}, {"lang": "zh"}, {"snapshot": "stale"},
                          {"h2_eligible": True}, {"status": "candidate"}, {"refs": ["bad"]}):
                with self.assertRaises(ValueError):
                    check_output({}, dict(row, **delta), "en", "adaptive", view, {})

    def test_lexical_at_cutoff_and_unbound(self):
        from axes220 import stage, diagnose
        from unittest.mock import patch
        from types import SimpleNamespace
        outside = dict(dense=80, lexical=31, fused=0)
        for place, reason in ((0, "cutoff"), (31, "cutoff"), (30, "route_fusion")):
            self.assertEqual(stage(0, [outside, dict(outside, lexical=place)]), reason)
        sample = dict(i=1, support=1, target="target")
        row = dict(i=1, group="sample", key="line", routes=[], final=[])
        with patch("axes220.panel", return_value=[("sample", sample)]), \
                patch("axes220.prior.line_at", return_value=("jump", 0)):
            result = diagnose(SimpleNamespace(lang="en"), {}, {"rows": [row]}, {})
            self.assertEqual(result["counts"], {"unbound": 1})

    def test_failure_receipt_precedes_raise(self):
        from process220 import execute
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from subprocess import TimeoutExpired, CompletedProcess
        import json
        cmd = ["cli"]
        with TemporaryDirectory() as tmp:
            for n, cause in enumerate((TimeoutExpired(cmd, 2, b"x"), FileNotFoundError(),
                                       CompletedProcess(cmd, 1, b"", b"failed"))):
                dest = Path(tmp) / str(n)
                with patch("process220.subprocess.run") as run:
                    if n == 2:
                        run.return_value = cause
                    else:
                        run.side_effect = cause
                    with self.assertRaises(ValueError):
                        execute(cmd, tmp, dest, 2)
                record = json.loads(dest.read_bytes())
                self.assertEqual(record["cmd"], cmd)
                self.assertEqual(record["error"], ("TimeoutExpired", "FileNotFoundError", "")[n])
                self.assertNotEqual(record["code"], 0)

    def test_markdown_inline_and_list_fences(self):
        from whole220 import pick
        sample = "Player gains health."
        for marker in ("```jump``` is a key.", "- ```md\nPlayer jumps.\n  ```",
                       "1. ~~~~\n~~~\nPlayer jumps.\n  ~~~~"):
            lines, reasons = pick("# Header\n" + marker + "\n" + sample, "en")
            self.assertEqual([p["line"] for p in lines], [len(reasons)])

    def test_grounded_hit_and_missing_position_denominator(self):
        from document_score220 import evaluate, summary
        from unittest.mock import patch
        item = dict(i=2, lang="en", support=1, target="a", line=1)
        passage = dict(start=0, end=12, line=1, final=["x", "hit"])
        data = dict(top=[dict(id="hit", lines=[1])], passages=[passage])
        with patch("document_score220.prior.line_at", return_value=("Gain health.", 0)):
            result = evaluate("set", item, data, "Gain health.", ["selected"], {"a": {"hit"}})
        self.assertEqual([result[k] for k in ("rank", "grounded", "anchor_rank")], [1, 1, 2])
        stats = summary([result, dict(result, rank=26, grounded=26),
                         dict(result, reason="weak", grounded=0, anchor_rank=0)])["direct"]
        self.assertEqual([stats[k] for k in ("n", "rank", "grounded", "anchor_rank")], [3, 2, 1, 2])

    def test_per_language_release_exercise(self):
        from release220 import check_language
        for refs, queries in ((set(), [1]), ({"a"}, [])):
            with self.assertRaises(ValueError):
                check_language("en", refs, queries)
        self.assertEqual(check_language("zh", {"a"}, [1])["queries"], 1)

    def test_nonempty_evaluation_must_replay_all_routes(self):
        from document_score220 import check_output, decoder
        from unittest.mock import patch
        from types import SimpleNamespace
        from whole220 import inspect_file
        from budget219 import plan
        from hashlib import sha256
        text = "Player jumps, then the player gains health."
        ids = list(range(30))
        refs = {k: str(k) for k in ids}
        view = dict(mode="evaluation", snapshot_id="pinned", catalog_version="v")
        index = SimpleNamespace(lang="en", view=view, refs=refs)
        raw = text.encode()
        self.assertGreater(len(plan(text, "en", "local")[1]), 1)
        part = dict(dense=ids, lexical=[], similarities=[.5]*30, final=ids)
        with patch("whole220.read_file", return_value=(text, sha256(raw).hexdigest())), \
                patch("budget219.protected", return_value=part):
            row = inspect_file(None, index, "selective")
        part = row["passages"][0]
        self.assertEqual(part["decision"], "ambiguous")
        state = decoder(ids, ["absent"] * 30, "en")
        with patch("document_score220.source", return_value=raw):
            def check(data):
                return check_output({}, data, "en", "selective", view, refs, state)
            check(row)
            for changes in (dict(catalog_version="obsolete"), dict(passages=[], top=[], refs=[]),
                            dict(arm="adaptive"), dict(status="unresolved")):
                with self.assertRaises(ValueError):
                    check(dict(row, **changes))
            for changes in (dict(decision="atomic"), dict(routes=part["routes"][:1]),
                            dict(pool=part["pool"][::-1])):
                with self.assertRaises(ValueError):
                    check(dict(row, passages=[dict(part, **changes)]))

    def test_recheck_D_candidates_and_version(self):
        from release220 import check_query
        from audit220 import edition
        node = dict(level="L2", id="one")
        view = dict(nodes={"ref": node})
        hit = dict(node=dict(node, ref="ref"),
                   comparison=dict(relation="related", strength="strong", basis="behavior", reason="action"))
        row = dict(text="jump", profile="D", level="L2", status="hit", source="all",
                   limit=10, total=1, matches=[hit], comparison="related", unresolved="review")
        check_query(row, "jump", view)
        for change in (dict(matches=[]), dict(total=2), dict(profile="A"), dict(unresolved=""),
                       dict(comparison=""), dict(matches=[dict(hit, comparison=None)]),
                       dict(matches=[dict(node=dict(node, ref="absent"))])):
            with self.assertRaises(ValueError):
                check_query(dict(row, **change), "jump", view)
        with self.assertRaises(ValueError):
            edition({"version": "3.0.0"})

    def test_line_accounting_is_reversible(self):
        from audit220 import trace
        from whole220 import pick
        text = "# Title\r\n\r\nPlayer gains health.\u2028~~~"
        selection, reasons = pick(text, "en")
        from collections import Counter
        row = dict(passages=selection, counts=dict(Counter(reasons)), lines=4)
        audit = trace(text, "en", row)
        self.assertEqual([text[a:b] for a, b, _ in audit], text.splitlines(keepends=True))
        self.assertEqual([reason for a, b, reason in audit], reasons)
        with self.assertRaises(ValueError):
            trace(text, "en", dict(row, counts={"selected": 4}))
