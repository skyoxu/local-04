"""Single-line gameplay context contracts. ADR-0040, ADR-0044, ADR-0045."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v218"))


class Fake:
    ids = list(range(100))
    refs = {i: str(i) for i in ids}
    lang = "en"
    view = dict(mode="author", snapshot_id="snap", catalog_version="ver")
    lex = True

    def __init__(self):
        self.calls = []

    def recall(self, text):
        start = 0 if not self.calls else 60
        self.calls.append(text)
        return list(range(start, start + 30)), list(range(30, 60)), [], [0.0] * 30


class Gameplay(unittest.TestCase):
    def test_no_inference_without_evidence(self):
        from context218 import search
        index = Fake()
        for q in ("# Board Game Design", "Version: 2.4", "Install the client dependencies",
                  "Author: Team Red", "Build with the Unity engine"):
            out = search(index, q)
            self.assertTrue(out["reason"])
            self.assertEqual((out["routes"], out["final"], out["refs"]), ([], [], []))
        self.assertFalse(index.calls)
        self.assertEqual(len(search(index, q, "baseline")["final"]), 30)

    def test_retain_ambiguous_or_playable(self):
        from context218 import plan
        for q in ("# \u73a9\u5bb6\u6bcf\u56de\u5408\u6d88\u80172\u70b9\u4f53\u529b", "\u751f\u547d\u503c < 2 \u65f6\u89d2\u8272\u5931\u53bb\u62a4\u76fe", "\u5373\u65f6\u56de\u5408"):
            self.assertFalse(plan(q, "zh", "gate")[0])
        for q in ("# Players gain 2 points", "Version 2: players unlock weapons",
                  "Spend 1 HP to move", "roll dice"):
            self.assertFalse(plan(q, "en", "local")[0])

    def test_no_invalid_fallback(self):
        from context218 import ARMS, search
        index = Fake()
        for arm in ARMS:
            for q in ("\u4e2d\u6587", "", " ", "abc\n", "ab\u2028cd", "?!", "x"*8193):
                with self.assertRaises(ValueError):
                    search(index, q, arm)
        self.assertFalse(index.calls)

    def test_literal_facets(self):
        from context218 import plan
        q = "  When the bell rings, players collect coins and gain a shield. "
        reason, spans = plan(q, "en", "facets")
        self.assertFalse(reason)
        self.assertEqual([q[a:b] for kind, a, b in spans],
                         [q, "When the bell rings", "players collect coins", "gain a shield"])
        self.assertEqual([kind for kind, a, b in spans], ["original", "condition", "action", "effect"])
        z = "\u82e5\u751f\u547d\u4f4e\u4e8e\u4e09\u70b9\uff0c\u73a9\u5bb6\u4e3e\u8d77\u76fe\u724c\u5e76\u6062\u590d\u4f53\u529b\u3002"
        self.assertEqual([z[a:b] for _, a, b in plan(z, "zh", "facets")[1][1:]],
                         ["\u82e5\u751f\u547d\u4f4e\u4e8e\u4e09\u70b9", "\u73a9\u5bb6\u4e3e\u8d77\u76fe\u724c", "\u6062\u590d\u4f53\u529b"])

    def test_scope_and_exceptions(self):
        from context218 import plan
        for q in ("Never run and gain momentum", "Use the key unless the door is open",
                  "If tired, do not run; gain nothing", "You can't shoot and jump"):
            self.assertEqual(len(plan(q, "en", "local")[1]), 1)
        for q in ("\u73a9\u5bb6\u4e0d\u80fd\u8df3\u8dc3\u5e76\u83b7\u5f97\u5956\u52b1", "\u9664\u975e\u4f11\u606f\uff0c\u5426\u5219\u6263\u9664\u751f\u547d"):
            self.assertEqual(len(plan(q, "zh", "local")[1]), 1)

    def test_local_boundaries_and_budget(self):
        from context218 import plan
        q = "Players open doors | Guards run away \u2192 Guards call allies; allies return"
        parts = lambda arm: [q[a:b] for _, a, b in plan(q, "en", arm)[1][1:]]
        self.assertFalse(parts("facets"))
        self.assertEqual(parts("local"), ["Players open doors", "Guards run away",
                                          "Guards call allies", "allies return"])
        routes = plan(" | ".join("gain " + str(i) for i in range(700)), "en", "local")[1]
        self.assertLessEqual(len(routes), 9)

    def test_quotas_and_refs(self):
        from context218 import search
        index = Fake()
        out = search(index, "Spend gold; open doors")
        self.assertEqual(out["final"][0], 0)
        self.assertTrue(set(range(5)).union((30, 31, 32, 60)) <= set(out["picks"]))
        self.assertEqual(len(set(out["final"])), 30)
        self.assertEqual(out["refs"], list(map(str, out["final"])))
        self.assertEqual(index.calls, ["Spend gold; open doors", "Spend gold", "open doors"])

    def test_no_novel_evidence(self):
        from context218 import merge
        for lex in ([], list(range(5))):
            route = dict(dense=list(range(30)), lexical=lex, final=list(range(30)))
            self.assertEqual(merge([route, route]), route["final"])

    def test_bounded_quotas_on_overlapping_routes(self):
        from random import Random
        from context218 import merge
        from protected217 import select
        rng = Random(231)
        for _ in range(400):
            d = rng.sample(range(52), 30)
            l = rng.sample(range(47), rng.randint(0, 30))
            raw = dict(dense=d, lexical=l, final=select(d, l, "protected"))
            result = merge([raw] + [dict(final=[x]) for x in range(70, 78)])
            self.assertEqual(result[0], d[0])
            self.assertEqual(len(result), 30)
            self.assertEqual(len(set(result)), 30)
            self.assertTrue(set(d[:5]+l[:3]) <= set(result[:10]))
            self.assertTrue(set(d[:21]+l[:5]) <= set(result))

    def test_panel(self):
        from measure218 import manifest
        p = manifest()["groups"]
        for group in ("prior", "native", "new", "blind"):
            self.assertEqual([sum(r["lang"] == l for r in p[group]) for l in ("zh", "en")], [12, 12])

    def test_negative_scoring(self):
        from score218 import metrics
        case = dict(support=1, rank=0, negative=14, visible=False, control_visible=True)
        stats = metrics([case])
        self.assertEqual(stats["direct"]["n"], 1)
        self.assertEqual(stats["refused_direct"], 1)
        self.assertEqual(stats["control"]["top"], [0, 0, 0, 1])
        self.assertIsNone(stats["partial"]["mrr10"])

    def test_replay_rejects_mismatched_span_and_refs(self):
        from score218 import replay
        index = Fake()
        from context218 import search
        query = "Spend gold; open doors"
        row = search(index, query)
        class Lex:
            def rank(self, q):
                return list(range(30, 60))
        args = query, "en", "local", index.ids, index.refs, Lex(), dict(enumerate(index.ids)), {}
        replay(row, *args)
        with self.assertRaises(ValueError):
            replay(dict(row, refs=[]), *args)
        row["routes"][-1]["end"] -= 1
        with self.assertRaises(ValueError):
            replay(row, *args)

    def test_punctuation_keeps_values_and_subjects(self):
        from context218 import plan
        def parts(q):
            return [q[a:b] for _, a, b in plan(q, "en", "local")[1][1:]]
        self.assertEqual(parts("Spend 1,500 gold and gain 2.5 health"),
                         ["Spend 1,500 gold", "gain 2.5 health"])
        self.assertIn("-10 health", parts("On hit: -10 health and -5 armor"))
        self.assertIn(">= 10 HP", parts("Limit: >= 10 HP; move slowly"))
        self.assertNotIn("Players gain 2. Guards attack",
                         parts("Players gain 2. Guards attack and retreat"))

    def test_metadata_requires_context(self):
        from context218 import plan
        for q in ("# Move Design", "Authors: Research Group", "**Status:** Draft",
                  "Install the client and click Next", "Platform: Jump", "Title: Cast"):
            self.assertTrue(plan(q, "en", "gate")[0], q)

    def test_baseline_identity(self):
        from score218 import check_archive
        with self.assertRaises(ValueError):
            check_archive("en", [{"routes": [dict(dense=[], similarities=[], lexical=[], final=[])]}]*72)

    def test_negation_compounds_and_state(self):
        from context218 import plan
        q = "Unable to move and heal while stunned"
        self.assertEqual(len(plan(q, "en", "local")[1]), 1)
        self.assertFalse(plan("# HP <= 0 -> Game over", "en", "gate")[0])
        self.assertTrue(plan("\u6784\u5efa\u6b65\u9aa4\u4e0e\u8fd0\u884c\u73af\u5883", "zh", "local")[0])
        q = "\u73a9\u5bb6\u5408\u5e76\u9053\u5177\uff0c\u83b7\u5f97\u5956\u52b1"
        self.assertEqual([q[a:b] for _, a, b in plan(q, "zh", "facets")[1][1:]],
                         ["\u73a9\u5bb6\u5408\u5e76\u9053\u5177", "\u83b7\u5f97\u5956\u52b1"])

    def test_bad_similarity(self):
        from score218 import replay
        from context218 import search
        index = Fake()
        q = "Run forward"
        row = search(index, q)
        row["routes"][0]["similarities"] = [2.0]*30
        with self.assertRaises(ValueError):
            replay(row, q, "en", "local", index.ids, index.refs, None, dict(enumerate(index.ids)), {})


    def test_exception_and_installation(self):
        from context218 import search
        index = Fake()
        for q in ("Install the client, click Next and press Enter",
                  "Install the client and press Enter"):
            self.assertEqual(search(index, q)["reason"], "technical")
        index.lang = "zh"
        for q in ("\u5e73\u53f0\uff1a\u684c\u9762\u7aef", "\u72b6\u6001\uff1a\u8349\u6848", "\u5b89\u88c5\u5411\u5bfc\uff1a\u70b9\u51fb\u4e0b\u4e00\u6b65\u5e76\u6309\u4e0b\u56de\u8f66"):
            self.assertTrue(search(index, q)["reason"])
        self.assertFalse(index.calls)
        for q in ("\u9664\u9996\u9886\u5916\uff0c\u6240\u6709\u654c\u4eba\u5931\u53bb\u62a4\u76fe", "\u9664\u4e86\u5b88\u536b\u4ee5\u5916\uff0c\u654c\u4eba\u53d7\u4f24\u5e76\u83b7\u5f97\u62a4\u76fe"):
            for arm in ("facets", "local"):
                self.assertEqual(len(search(index, q, arm)["routes"]), 1)

    def test_marked_condition_and_inequality(self):
        from context218 import plan
        for q in ("- If ready, players attack", "1. When ready, players attack"):
            self.assertEqual(plan(q, "en", "facets")[1][1][0], "condition")
        for q in ("\u5f97\u5206 \u2260 0\uff0c\u73a9\u5bb6\u6062\u590d\u4f53\u529b", "\u73a9\u5bb6\u7121\u6cd5\u79fb\u52d5\uff0c\u89d2\u8272\u5931\u53bb\u8b77\u76fe"):
            self.assertEqual(len(plan(q, "zh", "local")[1]), 1)
        self.assertFalse(plan("\u5e73\u53f0\u8df3\u8dc3", "zh", "gate")[0])

    def test_boundary_and_language_isolation(self):
        from context218 import search
        index = Fake()
        q = "Players attack while guards retreat and recover health"
        search(index, q)
        self.assertFalse(any("Players" in x and "guards" in x for x in index.calls[1:]))
        index.lang = "zh"
        for arm in ("facets", "local"):
            index.calls.clear()
            search(index, "\u73a9\u5bb6\u79fb\u52a8\uff5cgain health\uff5c\u654c\u4eba\u653b\u51fb\uff0c\u89d2\u8272\u6062\u590d", arm)
            self.assertNotIn("gain health", index.calls)
            self.assertFalse(any("\u73a9\u5bb6" in x and "\u654c\u4eba" in x for x in index.calls[1:]))
            with self.assertRaises(ValueError):
                search(index, "move", arm)

    def test_field_scope_and_inline_source(self):
        from context218 import search
        index = Fake()
        search(index, "Title: Orion; Players move", "local")
        self.assertNotIn("Orion", index.calls)
        self.assertIn("Players move", index.calls)
        self.assertFalse(search(index, "Gravity reverses (\x60physics.cpp:61\x60)")["reason"])

    def test_promotion_caps(self):
        from context218 import merge
        D = list(range(30))
        route = dict(dense=D, lexical=D, final=D)
        result = merge([route] + [{"final": [i]} for i in range(40, 48)])
        self.assertEqual(len(set(result[:10]) - set(D[:10])), 2)
        self.assertEqual(len(set(result) - set(D)), 4)

    def test_offsets(self):
        import measure218 as m
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as tmp, patch.object(m, "ROOT", Path(tmp).resolve()):
            path = m.ROOT / "artifacts/kb/item"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"   Jump!  \n")
            row = dict(path="artifacts/kb/item", line=1, lang="en",
                       sha256=m.digest(path.read_bytes()), line_hash=m.digest(b"Jump!"))
            self.assertEqual(m.line_at(row, "line", "prior"), ("Jump!", 3))
            row["line_hash"] = m.digest(b"   Jump!  ")
            self.assertEqual(m.line_at(row, "line", "new"), ("   Jump!  ", 0))

    def test_failed_worker_blocks_scoring(self):
        from score218 import report
        from trial218 import store, checked_receipts, schedule, digest, environment, START, HERE, PIN
        import json
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            path = Path(folder).resolve()
            complete = {}
            for pid, (lang, arm, tag) in enumerate(schedule(), 1):
                dest = path / (tag + ".json")
                nonce = str(pid)*32
                model = str(path / "model")
                args = [sys.executable, "-B", "-X", "utf8", str(HERE / "measure218.py"),
                        lang, arm, model, str(dest)]
                stamp = dict(instance=nonce, pid=pid, code=0, command=args, timed_out=False)
                store(dest, dict(instance=nonce, pid=pid, lang=lang, arm=arm, model=model,
                                 panel=PIN, sources=START, environment=environment()))
                store(dest.with_suffix(".exit"), stamp)
                complete[tag] = dict(stamp, sha256=digest(dest.read_bytes()))
            store(path / "complete.json", complete)
            self.assertEqual(len(checked_receipts(path)), 8)
            stamp["code"] = complete[tag]["code"] = 1
            dest.with_suffix(".exit").write_text(json.dumps(stamp), encoding="utf8")
            (path / "complete.json").write_text(json.dumps(complete), encoding="utf8")
            with self.assertRaisesRegex(ValueError, "failed or altered worker"):
                report(path)

    def test_timeout_cannot_publish(self):
        from trial218 import run
        import json
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        import subprocess
        with TemporaryDirectory() as tmp, patch("trial218.subprocess.Popen") as start:
            worker = start.return_value.__enter__.return_value
            worker.pid = 23
            worker.wait.side_effect = [subprocess.TimeoutExpired(["python"], 1), 0]
            folder = Path(tmp) / "run"
            with patch("builtins.print"), self.assertRaisesRegex(ValueError, "worker failed"):
                run(folder, Path(tmp), 1)
            worker.kill.assert_called_once_with()
            self.assertTrue(json.loads((folder / "baseline-zh.exit").read_bytes())["timed_out"])
            self.assertFalse((folder / "complete.json").exists())

    def test_other_scripts_and_implicit_exceptions(self):
        from context218 import plan
        for q, lang in (("\u0423\u0440\u043e\u043d 10", "en"), ("\u30d7\u30ec\u30a4\u30e4\u30fc\u304c\u653b\u6483\u3059\u308b", "zh")):
            with self.assertRaises(ValueError):
                plan(q, lang, "local")
        q = "All units apart from bosses take damage and drop gold"
        self.assertEqual(len(plan(q, "en", "local")[1]), 1)
        self.assertTrue(plan("# Player Health", "en", "local")[0])

    def test_navigation_and_inline_commands(self):
        from context218 import search
        index = Fake()
        for text in ("Install the client. Click Next and press Enter", "Run \x60npm install\x60"):
            self.assertEqual(search(index, text)["reason"], "technical")
        self.assertFalse(index.calls)

    def test_nested_chinese_conditions(self):
        from context218 import plan
        for q in ("\u73a9\u5bb6\u653b\u51fb\u540e\u82e5\u654c\u4eba\u5b58\u6d3b\uff0c\u654c\u4eba\u53cd\u51fb", "\u73a9\u5bb6\u79fb\u52a8\u540e\u5f53\u654c\u4eba\u9760\u8fd1\uff0c\u83b7\u5f97\u62a4\u76fe"):
            for arm in ("facets", "local"):
                spans = plan(q, "zh", arm)[1][1:]
                self.assertFalse(any("\u73a9\u5bb6" in q[a:b] and "\u654c\u4eba" in q[a:b] for _, a, b in spans))

    def test_metadata_scope_before_comma(self):
        from context218 import search
        index = Fake()
        search(index, "Title: Orion, Players move", "local")
        self.assertNotIn("Orion", index.calls)
        self.assertIn("Players move", index.calls)

if __name__ == "__main__":
    unittest.main()
