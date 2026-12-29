"""Local rule retrieval behavioral tests. ADR-0040/0043/0044/0045/0065."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[2] / "capabilities"
for version in ("v222", "v223", "v224"):
    sys.path.insert(0, str(HERE / version))
from blocks222 import partition
from atoms222 import features, atoms


class LedgerTests(unittest.TestCase):
    def test_original_partition_and_coordinates(self):
        text = ("# Play\r\n| Attack | Cost |\n|---|---|\n| Shields expire | 4 |\r\n"
                "  - Players attack\u2028Speed: 25\n\n~~~\n# Enemy\nPlayer attacks\n~~~\n"
                "<!--\n# secret\nPlayers recover health\n-->\n   Players gain health  ")
        rows, plans, choices = partition(text, "en")
        self.assertEqual(text, "".join(text[slice(*r["raw"])] for r in rows))
        self.assertEqual(["heading", "header", "divider", "table", "list", "parameter"],
                         [r["kind"] for r in rows[:6]])
        self.assertEqual(2, rows[3]["header"])
        self.assertEqual(1, rows[-1]["heading"])
        self.assertEqual([4, 5, 6, 16], [r["line"] for r in plans["diverse"][0]])
        self.assertEqual("Players gain health", text[rows[-1]["start"]:rows[-1]["end"]])

    def test_repeated_variants_do_not_hide_a_new_rule(self):
        q = "Player attacks and deals damage"
        sample = "\n".join(q + "!" * i for i in range(26)) + "\n- Shields expire"
        self.assertEqual([1, 27], [r["line"] for r in partition(sample, "en")[1]["diverse"][0]])

    def test_different_numbers_and_conditions(self):
        text = "\n".join("Player gains health if energy < " + str(i) for i in range(50))
        rows, plans, chosen = partition(text, "en")
        self.assertEqual(24, len(chosen))
        self.assertEqual(26, plans["diverse"][1].count("budget"))
        self.assertTrue(all(row["strong"] for row in rows))
        self.assertEqual(plans, partition(text, "en")[1])

    def test_weak_technical_and_language(self):
        text = "\x60Player gains health\x60\nreturn true;\n\u73a9\u5bb6\u5931\u53bb\u80fd\u91cf\nBeautiful scenery"
        self.assertEqual([], partition(text, "en")[2])
        self.assertEqual([3], [r["line"] for r in partition(text, "zh")[2]])
        with self.assertRaises(ValueError):
            partition("Only English", "zh")

    def test_link_requires_local_continuation_and_unique_binding(self):
        text = "Player gains health\nThen player recovers health every turn"
        rows = partition(text, "en")[0]
        self.assertEqual(1, rows[-1]["link"])
        for s in ["Then enemy recovers health", "Then player recovers energy", "Player gains health",
                  "\nThen player recovers health", "Then player never gains health",
                  "Then player gains health if wounded", "Then player gains health except on fire"]:
            self.assertIsNone(partition(text.splitlines()[0] + "\n" + s, "en")[0][-1]["link"])

    def test_literal_conditions(self):
        q = "\u73a9\u5bb6\u751f\u547d\u4e0d\u4f4e\u4e8e10%\u65f6\u6062\u590d\u80fd\u91cf"
        data = atoms(q)
        self.assertIn("condition/>=10%", features(data))
        self.assertNotIn("negative/no", features(data))
        self.assertIn("\u4e0d\u4f4e\u4e8e10%", [q[h["start"]:h["end"]] for h in data])
        self.assertIn("condition/<5", features(atoms("Enemy HP below 5.")))


from evidence223 import prepare, combine, categories


class EvidenceTests(unittest.TestCase):
    def test_repeat_does_not_inflate_and_remains_locatable(self):
        sample = "Player jumps\nPLAYER JUMPS!\nEnemy loses health\nPlayer attacks\nShields expire"
        rows, plans, _, _ = prepare(sample, "en")
        p = dict(final=["x"], routes=[dict(dense=["x"], lexical=["x"])])
        parts = [dict(p, line=i) for i in range(1, 6)]

        def result(n, mode="independent"):
            return combine(parts[:n], rows, sample, mode)[0]

        self.assertEqual(result(1)["score"], result(2)["score"])
        self.assertEqual([2], result(2)["corroborating"])
        self.assertEqual([1], result(5, "max")["lines"])
        self.assertEqual([1, 3, 4], result(5)["lines"])
        self.assertGreater(result(3)["score"], result(2)["score"])
        self.assertEqual(result(4)["score"], result(5)["score"])

    def test_limited_missing_category_allocation(self):
        sample = "\n".join("When player attacks enemy loses health if energy < " + str(i)
                           for i in range(30)) + "\nPlayers draw cards\nPlayer gains energy"
        rows, plans, queries, audit = prepare(sample, "en")
        selected = [r["line"] for r in plans["supplement"][0]]
        self.assertEqual(24, len(selected))
        self.assertIn(31, selected)
        self.assertIn(32, selected)
        self.assertLessEqual(len(audit["refill"]), 3)
        self.assertIn(31, audit["overlap"]["supplement"]["both"])
        self.assertEqual(8, len(audit["overlap"]["supplement"]["scan_only"]))
        self.assertEqual("Players draw cards", queries["31"])

    def test_no_supplement_without_missing_facts(self):
        text = "\n".join("Players gain energy if health > " + str(i) for i in range(30))
        _, plans, _, audit = prepare(text, "en")
        self.assertEqual([], audit["refill"])
        self.assertEqual(plans["diverse"], plans["supplement"])

    def test_no_link_vote_or_numeric_collapse(self):
        text = ("Player gains health\nThen player gains health every turn\n"
                "Player gains health if energy > 5\nPlayer gains health if energy > 6")
        rows = partition(text, "en")[0]
        parts = [dict(line=n, final=["x"], routes=[dict(dense=["x"], lexical=[])]) for n in range(1, 5)]
        actual = combine(parts, rows, text, "independent")[0]
        self.assertEqual([1, 3, 4], actual["lines"])

    def test_unknown_method_and_empty_input(self):
        self.assertEqual([], combine([], [], "", "structure"))
        with self.assertRaises(ValueError):
            combine([], [], "", "other")


from behavior224 import compare, shortlist, disjoint, model_adjustment, rankings


class RuleTests(unittest.TestCase):
    def test_explicit_negative_and_unknown(self):
        self.assertEqual(["polarity"], compare("Player cannot jump", "Player jumps")["conflicts"])
        self.assertEqual(["polarity"], compare("\u73a9\u5bb6\u4e0d\u80fd\u8df3\u8dc3", "\u73a9\u5bb6\u8df3\u8dc3")["conflicts"])
        self.assertEqual([], compare("Player cannot jump", "Jump button. Player attacks")["conflicts"])
        self.assertEqual([], compare("Enemy gains energy", "Energy")["conflicts"])
        self.assertEqual([], compare("Enemy jumps and attacks", "Player jumps")["conflicts"])

    def test_actor_effect_scope_and_argument(self):
        self.assertEqual(["effect"], compare("\u73a9\u5bb6\u6062\u590d\u751f\u547d", "\u73a9\u5bb6\u5931\u53bb\u751f\u547d")["conflicts"])
        self.assertEqual(["actor"], compare("Player gains energy", "Enemy gains energy")["conflicts"])
        self.assertEqual(["scope"], compare("Player attacks all enemies",
                                            "Player attacks one enemy")["conflicts"])
        self.assertEqual([], compare("Player gains health", "Player loses energy")["conflicts"])
        self.assertEqual([], compare("Player jumps except in combat", "Player never jumps")["conflicts"])

    def test_conditions_bound_to_the_same_argument(self):
        q = "If energy < 5 player gains health"
        self.assertEqual(["condition"], compare(q, "If energy >= 5 player gains health")["conflicts"])
        self.assertEqual([], compare(q, "If speed >= 5 player gains health")["conflicts"])
        self.assertEqual([], compare(q, "If energy >= 4 player gains health")["conflicts"])
        self.assertFalse(disjoint(">=1", "<=1"))
        self.assertFalse(disjoint(">=1%", "<1"))
        self.assertTrue(disjoint(">=1", "<1"))
        self.assertTrue(disjoint("=3", "<=2"))

    @staticmethod
    def example(gap):
        keys = [str(i) for i in range(30)]
        raw = dict(similarities=[.5, .5-gap], dense=keys, lexical=keys[::-1])
        return dict(routes=[raw], pool=keys)

    def test_only_ambiguous_under_budget(self):
        records = {str(i): self.example(g) for i, g in enumerate([.4, .023, .006, .001])}
        self.assertEqual({}, shortlist(["0"], records))
        self.assertEqual({}, shortlist(["1"], {"1": dict(routes=[])}))
        picks = shortlist(records.keys(), records)
        self.assertEqual(["3", "2"], list(picks))
        self.assertEqual(8, len(picks["3"]))
        self.assertEqual(8, len(set(picks["3"])))

    def test_model_and_rule_arms(self):
        row = self.example(.003)
        docs = {k: "neutral" for k in row["pool"]}
        docs["0"] = "Player cannot jump"
        docs["1"] = "Player jumps"
        group = shortlist(["1"], {"1": row})["1"]
        scores = {k: float(n) for n, k in enumerate(group)}
        orders, evidence = rankings(row, "Player jumps", docs, scores)
        self.assertEqual(["polarity"], evidence["0"]["conflicts"])
        self.assertEqual("0", orders["original"][0])
        self.assertEqual("1", orders["rules"][0])
        self.assertNotEqual(orders["original"], orders["bge"])
        self.assertEqual(4, len(orders))
        for value in orders.values():
            self.assertCountEqual(row["pool"], value)
        for bad in [{"0": 1.0}, {**scores, "0": float("nan")}, {**scores, "0": True}]:
            with self.assertRaises(ValueError):
                model_adjustment(orders["original"], bad)


from copy import deepcopy
import json
from tempfile import TemporaryDirectory
from retrieval224 import context, project, digest, scope, score_batch, queries
from verify224 import Replay, seal, timings, canonical, Counter


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.text = "Player gains energy"
        self.ids = ["key" + str(n) for n in range(30)]
        self.refs = {k: k + "@1" for k in self.ids}
        self.view = dict(mode="author", snapshot_id="s", catalog_version=1,
                         definitions_zh=list(self.refs.values()),
                         nodes={r: dict(id=k) for k, r in self.refs.items()})
        self.corpus = dict.fromkeys(self.ids, "neutral")
        self.context = context(self.text, "en", True)
        self.decoder = Replay((self.view, self.ids, list(self.corpus.values()), {}), "en", {})
        self.expected = scope("en", self.view)
        route = dict(dense=self.ids, lexical=[], similarities=[.9] + [.5] * 29, final=self.ids,
                     kind="original", start=0, end=len(self.text))
        self.row = dict(**self.expected, arm="selective", decision="atomic", reason="",
                        pool=self.ids, final=self.ids, picks=self.ids[:10],
                        refs=list(self.refs.values()), routes=[route])

    def output(self):
        return project(digest(self.text), self.text, self.context, {"1": self.row}, {},
                       self.expected, self.refs, self.corpus)

    def test_unaltered_can_replay(self):
        row = self.output()
        actual, _ = self.decoder.checked(row, self.text.encode(), True)
        self.assertEqual(self.text, actual)
        self.assertEqual(1, row["calls"])
        self.assertEqual(0, row["pairs"])
        self.assertFalse(row["h2_eligible"])
        self.assertEqual(15, len(row["results"]))

    def test_tamper_fails_closed(self):
        row = self.output()
        for path, value in [
            (["sha256"], "stale"), (["lang"], "zh"), (["mode"], "evaluation"),
            (["records", "1", "refs", 0], "missing@4"),
            (["ledger", 0, "start"], True),
            (["ledger", 0, "raw", 1], 1),
            (["results", "supplement/structure/combined", "top", 0, "lines"], [3]),
            (["records", "1", "routes", 0, "end"], 1), (["orders", "1", "bge"], []),
            (["scores"], {"1": {}}), (["calls"], True), (["h2_eligible"], True),
        ]:
            with self.subTest(path=path):
                bad = deepcopy(row)
                obj = bad
                for field in path[:-1]:
                    obj = obj[field]
                obj[path[-1]] = value
                with self.assertRaises(ValueError):
                    self.decoder.checked(bad, self.text.encode(), True)

    def test_scope_or_route_replacement_rejected(self):
        for k, v in [("lang", "zh"), ("mode", "evaluation"), ("snapshot", "gone"),
                     ("catalog_version", 2), ("routes", [self.row["routes"][0]] * 4)]:
            old, self.row[k] = self.row[k], v
            with self.assertRaises(ValueError):
                self.output()
            self.row[k] = old

    def test_no_signal_is_unresolved(self):
        text = "# Landscape\nScenery"
        row = project(digest(text), text, context(text, "en", True), {}, {},
                      self.expected, self.refs, self.corpus)
        self.assertTrue(all(r["status"] == "unresolved" for r in row["results"].values()))
        self.assertFalse(row["h2_eligible"])
        self.assertEqual(0, row["calls"])
        self.assertEqual({}, score_batch(None, {}, {}, self.corpus))

    def test_missing_receipt_and_unlabelled_queries(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                seal(Path(tmp))
        for payload in (b'[false]', b'[""]', b'[]', b'[{"text":"hello","target":"x"}]'):
            with self.assertRaises(ValueError):
                queries(payload)
        self.assertEqual(["hello"], queries(b'["hello"]'))

    def test_malformed_timing_never_counts(self):
        value = dict(cpu_ms=0.0, wall_ms=1.0)
        report = self.output()
        times = dict.fromkeys(["index", "recall", "scan", "bge", "project"], value)
        times["load_bge"] = None
        row = dict(report=report, timing=times, peak_mib=1.0)
        timings(row, Counter(), 0)
        for bad in [True, -1.0, float("inf")]:
            with self.assertRaises(ValueError):
                timings(dict(row, peak_mib=bad), Counter(), 0)
        times["load_bge"] = value
        with self.assertRaises(ValueError):
            timings(row, Counter(), 0)

    def test_incomplete_run_rejected_by_verify_entry(self):
        from verify224 import verify
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            with self.assertRaises(FileNotFoundError) as error:
                verify(base, base, base, base / "results", True)
            self.assertEqual("inputs.json", Path(error.exception.filename).name)
            self.assertFalse((base / "results").exists())

    def test_route_scalar_types_are_exact(self):
        for k, value in [("start", False), ("end", float(len(self.text)))]:
            row = deepcopy(self.output())
            row["records"]["1"]["routes"][0][k] = value
            with self.assertRaises(ValueError):
                self.decoder.checked(row, self.text.encode(), True)
        self.row["catalog_version"] = True
        with self.assertRaises(ValueError):
            self.output()

    def test_inline_code_control_cannot_make_the_main_arm_a_hit(self):
        q = "\x60Player gains energy\x60"
        self.row["routes"][0]["end"] = len(q)
        ctx = context(q, "en", True)
        row = project(digest(q), q, ctx, {"1": self.row}, {}, self.expected, self.refs, self.corpus)
        self.assertEqual("candidate", row["results"]["line/prior/original"]["status"])
        self.assertEqual("unresolved", row["status"])
        self.assertEqual("unresolved", row["results"]["supplement/structure/combined"]["status"])
