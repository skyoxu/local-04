"""Exercise the diagnostics' observable handoffs. ADR-0044/0045/0065."""
import json
from pathlib import Path
from subprocess import CompletedProcess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v220"))


def verified_targets(lang):
    # Full discovery also loads a historical module called reader. Match the
    # isolated v2.15 CLI import order and assert the resolved reader's identity.
    import subprocess
    args = [sys.executable, "-I", "-B", "-X", "utf8", "-c", r"""
import json
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from inputs220 import targets
from hybrid215 import catalog
expected = Path(sys.argv[1]).parent / "v23/reader.py"
if Path(sys.modules["reader"].__file__).resolve() != expected:
    raise RuntimeError("incorrect reader")
view, ids, _ = catalog("author", sys.argv[2])
print(json.dumps({k: sorted(v) for k, v in targets(view, ids).items()}))
""", str(Path(__file__).resolve().parents[2] / "capabilities/v220"), lang]
    reply = subprocess.run(args, check=True, capture_output=True, timeout=120)
    return {k: set(v) for k, v in json.loads(reply.stdout).items()}


class Witnesses(unittest.TestCase):
    def test_all_control_anchors_are_disjoint(self):
        from axes220 import probes
        for lang in ("en", "zh"):
            support = verified_targets(lang)
            cases = list(probes(lang, support))
            self.assertEqual(len(cases), 32)
            for _, _, q, good, other in cases:
                self.assertTrue(support[good].isdisjoint(support[other]))
                self.assertEqual(any("\u3400" <= ch <= "\u9fff" for ch in q), lang == "zh")

    def test_multiline_comments_keep_codepoints(self):
        from whole220 import pick
        hidden = "<!--\nPlayer jumps.\n-->"
        with self.assertRaises(ValueError):
            pick(hidden, "en")
        self.assertEqual(pick("# Title\n" + hidden, "en")[0], [])
        text = hidden + "\nPlayer gains health."
        selected, reasons = pick(text, "en")
        self.assertEqual([p["line"] for p in selected], [4])
        self.assertEqual(reasons[:3], ["markup"] * 3)
        self.assertEqual(selected[0]["start"], len(hidden)+1)

    def test_scoped_panel_and_unequal_sides(self):
        from axes220 import controls, definitions, probes
        support = verified_targets("en")
        exact = definitions(support)
        self.assertNotIn("definition.o:thirst", exact["resource.refill"])
        cases = list(probes("en", support))
        self.assertTrue(all(k == "condition" for _, k, _, a, b in cases if a == "ai.vision"))
        results = [dict(final=[next(iter(exact[a])), next(iter(exact[b]))] if n % 2 == 0 else [],
                        reason="" if n % 2 == 0 else "gate", decision="", refs=[])
                   for n, (_, _, _, a, b) in enumerate(cases)]
        with patch("axes220.search", side_effect=results):
            data = controls(SimpleNamespace(lang="en"), support, "adaptive")
        self.assertEqual([r["side"] for r in data["rows"]], ["positive", "alternative"] * 16)
        self.assertEqual([data["positive"][key] for key in
                          ("present", "intrusion", "both", "clean", "exact")], [16, 16, 16, 0, 16])
        self.assertEqual([data["alternative"][k] for k in ("present", "refused")], [0, 16])

    def test_diagnose_uses_last_route(self):
        from axes220 import diagnose
        sample = dict(i=1, support=1, target="target")
        row = dict(i=1, group="sample", key="line", routes=[1, 2], final=[])
        branches = [dict(dense=44, lexical=0, fused=0), dict(dense=7, lexical=2, fused=9)]
        with patch("axes220.panel", return_value=[("sample", sample)]), \
                patch("axes220.prior.line_at", return_value=("Player jumps.", 0)), \
                patch("axes220.branch", side_effect=branches):
            result = diagnose(SimpleNamespace(lang="en"), {"target": {"k"}}, {"rows": [row]}, {})
        self.assertEqual(result["counts"], {"merge": 1})
        self.assertEqual(result["rows"][0]["routes"], branches)

    def test_processor_requires_expected_exit_and_quiet_stderr(self):
        from process220 import execute
        with TemporaryDirectory() as tmp:
            for n, (code, err) in enumerate(((0, b""), (2, b"error"), (2, b""))):
                dest = Path(tmp) / str(n)
                response = CompletedProcess(["reader"], code, b"{}", err)
                with patch("process220.subprocess.run", return_value=response):
                    if n < 2:
                        with self.assertRaises(ValueError):
                            execute(["reader"], tmp, dest, 2, expected=2)
                    else:
                        execute(["reader"], tmp, dest, 2, expected=2)
                self.assertEqual(json.loads(dest.read_bytes())["code"], code)

    def test_native_exit_binds_command_and_output(self):
        from native220 import invoke, verify, PROFILE, MANIFEST
        data = dict(status="review", inference_version="1.6.3", h2_eligible=False,
                    document={"scanned": 1}, inference_sha256=PROFILE, manifest_sha256=MANIFEST,
                    presentation=dict(view="rules", confirmation_required=True))
        child = CompletedProcess([], 0, json.dumps(data).encode(), b"")
        item = {"path": "sample.md"}
        with TemporaryDirectory() as tmp, patch("native220.source", return_value=b"x"), \
                patch("process220.subprocess.run", return_value=child):
            folder = Path(tmp)
            invoke(folder, item, "m", False)
            verify(folder, item, "m", False)
            path = folder / "m.exit"
            ok = json.loads(path.read_bytes())
            for changes in (dict(cmd=ok["cmd"]+["--expand"]), dict(output="bad"), dict(cmd=[])):
                path.write_bytes(json.dumps(dict(ok, **changes)).encode())
                with self.assertRaises(ValueError):
                    verify(folder, item, "m", False)

    def test_pinned_envelope(self):
        from release220 import envelope
        header = dict(mode="author", filter_sha256="scope", snapshot_id="v")
        good = dict(header, id="q", catalog_version="version", schema="local-capability.result.v2")
        envelope(good, {"id": "q"}, header, "version", 0)
        for key in ("schema", "catalog_version", "id", "snapshot_id"):
            with self.assertRaises(ValueError):
                envelope(dict(good, **{key: "wrong"}), {"id": "q"}, header, "version", 0)

    def test_queries_are_counted_for_one_language_at_a_time(self):
        from release220 import requests
        def panel(lang):
            return [("group", {})] * (2 if lang == "zh" else 1)
        view = dict(definitions_zh=[], nodes={})
        row = json.dumps(dict(refs=["sample"], passages=[dict(start=0, end=1)])).encode() + b"\n"
        with TemporaryDirectory() as tmp, patch("release220.panel", side_effect=panel), \
                patch("release220.catalog", return_value=(view, [], [])), \
                patch("release220.decoder"), patch("release220.check_output", return_value=("x", [])):
            folder = Path(tmp)
            for arm in ("selective", "adaptive"):
                for lang in ("zh", "en"):
                    (folder / (arm+"-"+lang+".jsonl")).write_bytes(row * len(panel(lang)))
            _, queries, _, langs = requests(folder, "author", None, view, None)
        self.assertEqual([len(queries), langs["zh"]["queries"], langs["en"]["queries"]], [3, 2, 1])

    def test_english_heavy_action_table_is_not_chinese_prose(self):
        from whole220 import pick
        table = "Actions \u53ca state: Jump 5, Move 10, Attack 3."
        self.assertEqual(pick(table, "zh"), ([], ["mixed"]))

    def test_unbound_direct_stays_in_the_denominator(self):
        from document_score220 import summary, evaluate
        item = dict(i=1, lang="en", support=1, target="missing", line=1)
        with patch("document_score220.prior.line_at", return_value=("Gain health.", 0)):
            row = evaluate("case", item, dict(passages=[], top=[]), "Gain health.", ["budget"], {})
        self.assertEqual((row["rank"], row["unbound"], summary([row])["direct"]["n"]), (0, True, 1))

    def test_code_tables_do_not_supply_action_signals(self):
        from whole220 import pick
        text = "| Name | `Player/` | `Attack()` |\nPlayer gains health."
        selected, reasons = pick(text, "en")
        self.assertEqual(reasons, ["technical", "selected"])
        self.assertEqual([p["line"] for p in selected], [2])

    def test_journal_keeps_failure_location(self):
        from progress220 import journal
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "run"
            with self.assertRaises(ValueError):
                with journal(f) as emit:
                    emit("coverage", lang="en")
                    raise ValueError("missing route")
            events = [json.loads(x) for x in f.read_bytes().splitlines()]
            self.assertEqual([e["step"] for e in events], ["start", "coverage", "failed"])
            self.assertEqual(events[-1]["error"], "ValueError")

    def test_same_language_entries_share_replay_state(self):
        from document_score220 import run_all
        def collect(folder, lang, model, arm, run, seen):
            self.assertNotIn("unexpected", seen)
            if arm == "selective":
                self.assertFalse(seen)
                seen["sentence"] = lang
            else:
                self.assertEqual(seen, {"sentence": lang})
                raise ValueError("different vector")
            return dict(summary=dict(direct=0))
        with patch("document_score220.collect", side_effect=collect), TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "different vector"):
                run_all(Path(tmp), None, False)

    def test_table_header_has_no_vote(self):
        from whole220 import pick
        text = "| Enemy | Health | Score |\n|---|---:|---|\n| Player gains health. | 50 | 0 |"
        selected, reasons = pick(text, "en")
        self.assertEqual([p["line"] for p in selected], [3])
        self.assertEqual(reasons[:2], ["markup", "markup"])

    def test_text_alternatives_and_quoted_rules_are_not_paths(self):
        from whole220 import pick
        text = ("\u73a9\u5bb6\u653b\u51fb/\u9632\u5fa1\u3002\n"
                "\u89c4\u5219 `\u73a9\u5bb6\u83b7\u5f97\u7ecf\u9a8c`\u3002")
        selected, reasons = pick(text, "zh")
        self.assertEqual(reasons, ["selected", "selected"])
        self.assertEqual([p["line"] for p in selected], [1, 2])
        body = "`Player gains health.`\nPlayer/Attack.cs\n| `Player/` | `Attack()` |"
        self.assertEqual(pick(body, "en")[1], ["selected", "technical", "technical"])
