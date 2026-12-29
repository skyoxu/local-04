"""Evaluation integrity cases for the local rule experiments. ADR-0040/0043/0044/0045."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v224"))
from behavior224 import compare, disjoint
from evidence223 import prepare, combine
from atoms222 import features, atoms


class AssessmentTests(unittest.TestCase):

    def test_model_bindings_and_actual_group_projections(self):
        from retrieval224 import project, scope, context, digest, score_batch, shortlist
        from verify224 import credit
        from unittest.mock import patch

        class Oracle:
            def score(self, query, passages):
                self.seen = (query, passages)
                return [float(n) for n in range(len(passages))]

        text = "Player jumps"
        keys = ["k" + str(i) for i in range(30)]
        corpus = {k: "neutral " + k for k in keys}
        corpus["k0"], corpus["k1"] = "Player cannot jump", "Player jumps"
        refs = {k: k + "@1" for k in keys}
        raw = dict(kind="original", start=0, end=len(text), dense=keys, lexical=[],
                   similarities=[.7, .697] + [.4] * 28, final=keys)
        expected = scope("en", dict(mode="author", snapshot_id="s", catalog_version=1))
        row = dict(**expected, arm="selective", reason="", decision="atomic", pool=keys,
                   picks=keys[:10], refs=list(refs.values()), routes=[raw], final=keys)
        ctx = context(text, "en", True)
        selected = shortlist(["1"], {"1": row})
        oracle = Oracle()
        scores = score_batch(oracle, selected, {"1": text}, corpus)
        wanted = ["k0", "k1", "k2", "k7", "k8", "k9", "k10", "k11"]
        self.assertEqual((text, [corpus[k] for k in wanted]), oracle.seen)
        self.assertEqual(7., scores["1"]["k11"])
        output = project(digest(text), text, ctx, {"1": row}, scores, expected, refs, corpus)
        group = "supplement/structure/"
        self.assertEqual(8, output["pairs"])
        self.assertEqual(["k0", "k1", "k2", "k1"],
                         [output["results"][group + arm]["top"][0]["id"]
                          for arm in ("original", "rules", "bge", "combined")])
        item = dict(i=1, target="k0", support=1, lang="en", line=1)
        with patch("document_score220.prior.line_at", return_value=(text, 1)):
            judged = dict(credit(output, ctx, "mock", item, text, {"k0": {"k0"}}))
        for arm in ("original", "rules", "bge", "combined"):
            self.assertEqual(output["orders"]["1"][arm].index("k0") + 1, judged[group+arm]["anchor_rank"])
        self.assertEqual(["k1", "k2", "k3", "k4", "k5", "k0"], output["orders"]["1"]["combined"][:6])
        # A four-place penalty ties the fifth item. Stable order puts k0 first in the tie.
        self.assertEqual([1, 4, 3, 6], [judged[group+a]["grounded"]
                                       for a in ("original", "rules", "bge", "combined")])
        self.assertGreater(judged[group + "rules"]["rank"], 1)
        self.assertGreater(judged[group + "bge"]["anchor_rank"], 1)

    def test_no_completed_progress_on_seal_failure(self):
        import tempfile
        from unittest.mock import patch
        from measure224 import collect, save

        def fail_seal(path, data):
            if path.name == "sealed.json":
                raise OSError("no space for receipts")
            save(path, data)

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "trial"
            with patch("measure224.save", side_effect=fail_seal), patch("measure224.PARTS", ()), \
                    patch("measure224.sources", return_value={}):
                with self.assertRaisesRegex(OSError, "no space"):
                    collect(folder, folder, folder)
            progress = (folder / "progress").read_text(encoding="utf-8")
            self.assertNotIn('"complete"', progress)
            self.assertIn('"failed"', progress)

    def test_lexical_disagreement_gate(self):
        from behavior224 import shortlist
        keys = list(range(30))
        for lexical, expected in [([1], True), ([0], False), ([], False)]:
            route = dict(lexical=lexical, dense=keys, similarities=[.7, .677])
            result = shortlist(["1"], {"1": dict(routes=[route], pool=keys)})
            self.assertEqual(expected, bool(result))
            if expected:
                self.assertEqual([0, 1, 2, 7, 8, 9, 10, 11], result["1"])

    def test_select_diverse_before_refill(self):
        text = "\n".join("When player attacks enemy loses health if energy < " + str(i)
                         for i in range(24)) + "\nWhenever player moves player gains stamina"
        _, plans, _, _ = prepare(text, "en")
        self.assertEqual("selected", plans["diverse"][1][-1])
        self.assertEqual(1, plans["diverse"][1][:24].count("budget"))

    def test_scores_differ_between_rows(self):
        from retrieval224 import score_batch

        class Pairs:
            def score(self, query, passages):
                return [float(len(query) * 10 + len(p)) for p in passages]

        got = score_batch(Pairs(), {"1": ["b", "a"], "6": ["a", "b"]},
                          {"1": "A", "6": "BBB"}, {"a": "k", "b": "abc"})
        self.assertEqual({"1": {"b": 13., "a": 11.}, "6": {"a": 31., "b": 33.}}, got)

    def test_anchored_pairs_and_hard_side(self):
        from unittest.mock import patch
        from verify224 import paired, validate_controls

        def fixtures(lang):
            return [("group", dict(i=i, line="A"+str(i), control="B"+str(i),
                                   target="a", support=1)) for i in range(60)]

        def probes(lang, support):
            return [(i, "actor", "q"+str(i), "a", "b") for i in range(32)]

        support = {"a": {"a", "broad"}, "b": {"b"}}
        inputs = [s+str(i) for i in range(60) for s in "AB"] + ["q"+str(i) for i in range(32)]
        cases = [["a"], ["b"], ["a", "b"], ["broad"], ["other"], [], ["a"], ["b"]]
        orders = [["a"], ["b"]] * 60 + cases * 4
        with patch("verify224.panel", fixtures), patch("verify224.probes", probes), \
                patch("verify224.prior.line_at", side_effect=lambda d, k, g: (d[k], 0)), \
                patch("verify224.definitions", return_value={"a": {"a"}, "b": {"b"}}):
            validate_controls(inputs, "en", support)
            with self.assertRaisesRegex(ValueError, "control order"):
                validate_controls([inputs[1], inputs[0], *inputs[2:]], "en", support)
            actual = paired(orders, "en", support)
        self.assertTrue(all(row["rank"] == 1 and not row["negative"] for row in actual["anchors"]))
        for row, order in zip(actual["hard"], cases * 4, strict=True):
            self.assertEqual("b" in order, row["intrusion"])
            self.assertEqual("b" in order and "a" in order, row["both"])
            self.assertEqual(not order, row["refused"])
            self.assertEqual(bool({"a", "broad"} & set(order)) and "b" not in order, row["clean"])
            self.assertEqual("a" in order and "b" not in order, row["clean_exact"])

    def test_sealed_six_parts_and_terminal_marker(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from verify224 import seal, artifact, save, FILES, PARTS, LANGS

        with TemporaryDirectory() as tmp, patch("verify224.sources", return_value={}):
            folder = Path(tmp)
            save(folder/"inputs.json", dict(files={}, bge=FILES, parts=list(PARTS)))
            stamp = {}
            for key in [p+"-"+lang for p in PARTS for lang in LANGS]:
                for suffix in (".exit", ".jsonl"):
                    (folder/(key+suffix)).write_bytes(b"header")
                stamp[key] = dict(body=artifact(folder/(key+".jsonl")), exit=artifact(folder/(key+".exit")))
            save(folder/"sealed.json", dict(input=artifact(folder/"inputs.json"), outputs=stamp))
            save(folder/"progress", {"step": "complete"})
            self.assertEqual(stamp, seal(folder)["outputs"])
            (folder/"progress").write_bytes(b'{"step":"failed"}')
            with self.assertRaisesRegex(ValueError, "unfinished trial"):
                seal(folder)

    def test_reader_receipt_contents_must_match(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from verify224 import verify_reader

        def reopen(folder, mode, groups, queries):
            dest = folder / ("open-" + mode)
            dest.mkdir()
            (dest/"probe.exit").write_bytes(b"receipt")
            return "ok"

        with TemporaryDirectory() as tmp, patch("verify224.reopen", reopen):
            path = Path(tmp)
            reopen(path, "author", {}, [])
            self.assertEqual("ok", verify_reader(path, "author", {}, [], True))
            (path/"open-author/probe.exit").write_bytes(b"stale")
            with self.assertRaisesRegex(ValueError, "reader receipt changed"):
                verify_reader(path, "author", {}, [], True)

    def test_bge_consistency_applies_to_duplicate_queries(self):
        from retrieval224 import project, scope, context, digest, shortlist
        from verify224 import Replay
        text = "Player jumps"
        keys = ["k" + str(i) for i in range(30)]
        corpus = dict.fromkeys(keys, "neutral")
        refs = {k: k + "@1" for k in keys}
        view = dict(mode="author", snapshot_id="s", catalog_version=1, definitions_zh=list(refs.values()),
                    nodes={r: dict(id=k) for k, r in refs.items()})
        raw = dict(kind="original", start=0, end=len(text), dense=keys, lexical=[],
                   similarities=[.7, .697] + [.4] * 28, final=keys)
        expected = scope("en", view)
        record = dict(**expected, arm="selective", reason="", decision="atomic", pool=keys,
                      picks=keys[:10], refs=list(refs.values()), routes=[raw], final=keys)
        ctx = context(text, "en", True)
        replay = Replay((view, keys, list(corpus.values()), {}), "en", {})

        def run(score):
            logits = {"1": dict.fromkeys(shortlist(["1"], {"1": record})["1"], score)}
            report = project(digest(text), text, ctx, {"1": record}, logits, expected, refs, corpus)
            replay.checked(report, text.encode(), True)

        run(1.0)
        run(1.0)
        with self.assertRaisesRegex(ValueError, "inconsistent BGE"):
            run(-1.)

    def test_query_serialization_preserves_pairs(self):
        from unittest.mock import patch
        from measure224 import batch, digest
        import json
        ids, strings = ["id"], ["game"]
        index = digest(json.dumps((ids, strings)).encode())
        profile = dict(index={"en": index}, snapshot="s")
        texts = [s+str(i) for i in range(60) for s in "AB"] + ["q"+str(i) for i in range(32)]
        rows = [(("group", i, "key"), t) for i, t in enumerate(texts)]
        with patch("measure224.catalog", return_value=(dict(snapshot_id="s"), ids, strings)), \
                patch("measure224.prior.manifest", return_value=profile), \
                patch("measure224.cases", return_value=rows), patch("measure224.targets", return_value={}):
            cmd, payload, inputs, _ = batch("controls", "en", Path("."), Path("."))
        self.assertEqual(texts, json.loads(payload))
        self.assertEqual(texts, inputs)
        self.assertEqual("--controls", cmd[-1])

    def test_dropped_duplicate_is_visible_but_not_credited(self):
        from retrieval224 import project, scope, context, digest
        from verify224 import credit
        from unittest.mock import patch
        text = "Player jumps\nPLAYER JUMPS!"
        ctx = context(text, "en", True)
        ids = ["k" + str(i) for i in range(30)]
        refs = {k: k + "@1" for k in ids}
        expected = scope("en", dict(mode="author", snapshot_id="s", catalog_version=1))
        route = dict(dense=ids, lexical=[], similarities=[.9] + [.6]*29, kind="original",
                     start=0, end=12, final=ids)
        row = dict(**expected, arm="selective", decision="atomic", reason="", pool=ids, final=ids,
                   picks=ids[:10], refs=list(refs.values()), routes=[route])
        records = {k: dict(row, routes=[dict(route, end=len(q))]) for k, q in ctx[2].items()}
        report = project(digest(text), text, ctx, records, {}, expected, refs, dict.fromkeys(ids, "neutral"))
        key = "supplement/structure/combined"
        top = report["results"][key]["top"][0]
        self.assertEqual([1], top["lines"])
        self.assertEqual([2], top["unqueried"])
        item = dict(i=0, target="k0", support=1, lang="en", line=2)
        with patch("document_score220.prior.line_at", return_value=("PLAYER JUMPS!", 1)):
            result = dict(credit(report, ctx, "mock", item, text, {"k0": {"k0"}}))[key]
        self.assertEqual(0, result["grounded"])
        self.assertTrue(result["repeat"])

    def test_long_qualifiers_cannot_be_collapsed(self):
        prefix = "Player restores 5 health every turn at the village fountain at "
        text = prefix+"dawn\n"+prefix+"dusk"
        from evidence223 import combine, prepare
        rows = prepare(text, "en")[0]
        parts = [dict(line=n, final=["x"], routes=[dict(dense=["x"], lexical=[])]) for n in (1, 2)]
        self.assertEqual([1, 2], combine(parts, rows, text, "independent")[0]["lines"])
        self.assertEqual([], compare("Player cannot attack towers", "Player attacks gates")["conflicts"])
