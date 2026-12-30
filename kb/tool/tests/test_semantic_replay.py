"""Independent end-to-end boundary checks for S20. ADR-0040/0043/0044/0045/0065."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import json
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v225"))
from trial225 import project, prepare, retrieve, scope, key
from topology225 import ledger, revision_delta, links, reconcile, inspect
from selection225 import aggregate
from hybrid215 import BM25
from verify225 import readback
from verify224 import Replay
from measure225 import panels
import generate225 as controller
from generator225 import PASSES, prompts, binding, subset, canonical


def fixture(text, lang="en", generated=None):
    raw = text.encode()
    ctx = prepare(raw, lang, generated or {})
    ids = [f"doc-{i}" for i in range(40)]
    docs = ["Player" if lang == "en" else "\u534a\u5f84"] * 40
    book = {"frozen-" + i: {"id": i} for i in ids}
    refs = {v["id"]: k for k, v in book.items()}
    view = dict(mode="author", catalog_version="example", snapshot_id="snapshot",
                definitions_zh=list(book), nodes=book)
    index = SimpleNamespace(view=view, lang=lang, ids=ids, refs=refs, lex=BM25(docs, lang))
    index.recall = lambda q: (list(range(30)), index.lex.rank(q), None, [1-i/100 for i in range(30)])
    records = {n: retrieve(index, q) for n, q in ctx[2].items()}
    data = project(raw, key("test.md"), ctx, records, scope(lang, view), refs, dict(zip(ids, docs)))
    return data, Replay((view, ids, docs, {}), lang, {})


class ReplayTests(unittest.TestCase):
    def test_readback_rejects_wrong_span_and_reverse_edge(self):
        tagged = "\u73a9\u5bb6\u653b\u51fb\u3002\n\u3010\u9677\u9631\u3011\u534a\u5f84\uff1a3\n"
        tagged += "\u73a9\u5bb6\u653b\u51fb\u3002\n" * 23
        for text, lang, n in [("Player gains health.", "en", "1"), (tagged, "zh", "2")]:
            data, verifier = fixture(text, lang)
            args = text.encode(), "test.md", {}, data, verifier
            readback(*args)
            record = data["records"][n]
            self.assertEqual(lang == "zh", record["decision"] == "label")
            route = record["routes"][0]
            route["end"] -= 1
            with self.assertRaises(ValueError):
                readback(*args)
            route["end"] += 1
            data["graph"]["definitions"].clear()
            with self.assertRaises(ValueError):
                readback(*args)

    def test_generated_and_grouped_results_have_distinct_paths(self):
        body = "Player attacks.\nBasic attack.\n" + "Player attacks.\n" * 23
        arms, _ = fixture(body, generated={"extract": {2: "E"}, "audit": {2: "R"}})
        self.assertEqual([2], arms["cases"]["reconciled"]["added"])
        self.assertEqual([25], arms["cases"]["reconciled"]["removed"])
        self.assertEqual([], arms["cases"]["audit"]["added"])
        data, _ = fixture("Player gains health.\nThen player recovers health.")
        ranked = data["cases"]["line"]["ranking"]
        self.assertEqual([1, 2], ranked["prior"][0]["lines"])
        self.assertEqual([1], ranked["grouped"][0]["lines"])

    def test_collection_cannot_seal_replaced_earlier_panel(self):
        import measure225 as measure

        for changed in (None, "author-zh.jsonl", "author-zh.exit"):
            with self.subTest(changed=changed), TemporaryDirectory() as tmp:
                folder = Path(tmp) / "group"

                def fake(tag, cmd, run, payload):
                    if run:
                        tag.with_suffix(".jsonl").write_bytes(b"{}\n")
                        tag.with_suffix(".exit").write_bytes(b"receipt")
                        if changed and tag.name == "author-en":
                            (folder / changed).write_bytes(b"other")
                    return tag.with_suffix(".jsonl").read_bytes()

                with patch.object(measure, "emitted", side_effect=fake), \
                        patch.object(measure, "validate_e5"), \
                        patch.object(measure, "inputs", return_value=([], b"", [1], None)):
                    if not changed:
                        measure.collect(folder, folder, {})
                        self.assertTrue(measure.seal(folder, {}))
                        continue
                    with self.assertRaisesRegex(ValueError, "changed"):
                        measure.collect(folder, folder, {})
                    self.assertFalse((folder / "sealed.json").exists())
                    self.assertIn('"failed"', (folder / "progress").read_text(encoding="utf-8"))

    def test_real_panel_contract(self):
        self.assertEqual([("author", "zh"), ("author", "en"),
                          ("evaluation", "zh"), ("evaluation", "en")], panels({}))
        self.assertEqual([("author", "zh"), ("author", "en")], panels({"x": {}}))

    def test_blank_breaks_both_grouped_and_capped_votes(self):
        for separator, parent, votes in [("\n", 1, [1]), ("\n\n", None, [1, 3])]:
            text = "Player gains health." + separator + "Then player recovers health every turn."
            data, _ = fixture(text)
            index = str(len(text.splitlines()))
            self.assertEqual(parent, data["graph"]["nodes"][index]["parent"])
            for method in ("grouped", "capped"):
                self.assertEqual(votes, data["cases"]["line"]["ranking"][method][0]["lines"])

    def test_underlined_peer_removes_previous_explicit_ancestor(self):
        def graph(title):
            text = f"# {title}\n\nMultiplayer\n===========\nPlayer gains health."
            raw = text.encode()
            rows = ledger(raw, "en")
            reconcile(rows, inspect(text), {})
            return links(rows, text, {"lang": "en"}, "game", sha256(raw).hexdigest())

        before, after = graph("Tutorial"), graph("Campaign")
        self.assertIn(before["nodes"]["5"]["assertion"], revision_delta(before, after)["retained"])

    def test_underlined_title_invalidates_rule_until_next_peer(self):
        def graph(title, underline):
            text = f"{title}\n{underline}\n### Recovery\nPlayer gains health.\n# End\nPlayer loses health."
            raw = text.encode()
            rows = ledger(raw, "en")
            reconcile(rows, inspect(text), {})
            return links(rows, text, {"lang": "en"}, "game", sha256(raw).hexdigest())

        for bar in ("============", "------------"):
            first = graph("Combat Rules", bar)
            other = graph("Safe Zone Rules", bar)
            delta = revision_delta(first, other)
            self.assertIn(first["nodes"]["4"]["assertion"], delta["recheck"])
            self.assertIn(first["nodes"]["6"]["assertion"], delta["retained"])

    def test_nested_scope_invalidation(self):
        def graph(actor):
            text = f"# {actor}\n## Recovery\nPlayer gains health."
            raw = text.encode()
            rows = ledger(raw, "en")
            reconcile(rows, inspect(text), {})
            return links(rows, text, {"lang": "en"}, "game", sha256(raw).hexdigest())

        old, new = graph("Campaign"), graph("Multiplayer")
        self.assertEqual([old["nodes"]["3"]["assertion"]], revision_delta(old, new)["recheck"])

    def test_no_backwards_frequency_and_no_duplicate_strong_member(self):
        def votes(text, indices):
            rows = ledger(text.encode(), "en")
            parts = [dict(line=n, literal=text.splitlines()[n-1], final=["x"],
                          routes=[dict(dense=["x"], lexical=[])]) for n in indices]
            return aggregate(parts, rows)[0]["lines"]

        self.assertEqual([1], votes("Player gains health.\nPlayer gains health.\n"
                                    "Then player recovers health every turn.", [1, 2]))
        self.assertEqual([2], votes("Player gains health.\nThen player recovers health.\n"
                                    "Player recovers health.\nThen player recovers health.", [2, 4]))

    def test_cost_stamp_and_altered_receipt(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "source.md"
            path.write_bytes(b"Player gains health.")
            rev = controller.hashfile(path)
            meta = {"samples": [{"path": str(path), "sha256": rev}]}
            controller.save(root / "inputs.json", meta)
            controller.save(root / "progress", {"step": "complete"})

            def record(cost):
                for task in PASSES:
                    ids, data = next(prompts(subset(path.read_text(encoding="utf8")), task))
                    row = {"source": rev, "pass": task, "blocks": [
                        dict(binding=binding(ids, data), input=88, output=3, answer="1E")],
                        "cpu": cost, "seconds": cost, "peak_mib": 200}
                    body = (canonical(row) + "\n").encode()
                    (root / (task + ".jsonl")).write_bytes(body)
                    (root / (task + ".stderr")).write_bytes(b"")
                    cmd = controller.command(root, meta["samples"], task)
                    (root / (task + ".exit")).write_bytes(canonical(dict(command=cmd, code=0,
                        stderr=sha256(b"").hexdigest(), output=sha256(body).hexdigest())).encode())
                (root / "sealed.json").write_bytes(canonical(controller.stamp(root, root, meta)).encode())

            with patch.object(controller, "fields", return_value=meta):
                record(1)
                a = controller.verified(root, root)
                record(2)
                b = controller.verified(root, root)
                self.assertEqual(a, b)
                self.assertNotEqual(a.stamp, b.stamp)
                (root / "audit.jsonl").write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    controller.verified(root, root)

    def test_no_continuation_across_exception(self):
        for suffix in (" excluding boss fights.", " without relics.", " apart from the first."):
            body = "Player gains health.\nThen player recovers health every turn" + suffix
            self.assertIsNone(ledger(body.encode(), "en")[1]["link"])

    def test_action_and_effect_overlap_without_changing_substitution_policy(self):
        for text, lang in (("Player attacks.", "en"), ("\u73a9\u5bb6\u79fb\u52a8\u3002", "zh")):
            row = prepare(text.encode(), lang, {})[0][0]
            self.assertIn(row["primary"], ("R", "E"))
            self.assertEqual("overlap", row["status"])
        row = {"line": 1, "primary": "N", "reason": "selected", "weight": 1}
        reconcile([row], {1: [{"type": "C", "start": 0, "end": 2}]}, {})
        self.assertEqual("different_roles", row["status"])

    def test_fixed_replay_rejects_another_batch_and_prevents_prior_drift(self):
        from fixed_replay225 import compare_cases, check_batch
        from selection225 import prepare, rankings
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "sealed.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "batch"):
                check_batch(path, {})
        body = "Player gains health.\nThen player recovers health."
        data, _ = fixture(body)
        ctx = prepare(body.encode(), "en", {})
        current = rankings(ctx, data["records"])[0]
        before = data["cases"]
        self.assertFalse(any(compare_cases(before, current).values()))
        before["line"]["ranking"]["capped"][0]["score"] = 8
        self.assertEqual(1, compare_cases(before, current)["line/capped"])
        self.assertNotEqual(8, current["line"]["ranking"]["capped"][0]["score"])
        before["line"]["ranking"]["prior"][0]["score"] = 8
        with self.assertRaisesRegex(ValueError, "prior"):
            compare_cases(before, current)

    def test_fixed_replay_must_keep_the_exact_selection(self):
        from fixed_replay225 import compare_cases
        from copy import deepcopy
        before = fixture("Player gains health.")[0]["cases"]
        for field in ("selected", "calls", "added", "removed"):
            after = deepcopy(before)
            after["audit"][field] = None
            with self.assertRaisesRegex(ValueError, "selection"):
                compare_cases(before, after)

    def test_exception_cuts_the_chain_without_poisoning_the_next_continuation(self):
        first = "Player gains health every turn excluding boss fights."
        second = "Then player recovers health."
        third = "Then player recovers health every second."
        rows = ledger("\n".join((first, second, third)).encode(), "en")
        self.assertEqual([None, None, 2], [r["link"] for r in rows])
        self.assertEqual([], rows[1]["cadence"])
        self.assertEqual([1, 2, 2], [r["root"] for r in rows])
        parts = [dict(line=i, literal=literal, final=["x"], routes=[dict(dense=[], lexical=[])])
                 for i, literal in [(2, second), (3, third)]]
        self.assertEqual([2], aggregate(parts, rows)[0]["lines"])

    def test_explicit_scope_after_frequency_is_not_a_plain_period(self):
        for phrase, parent in [("every turn", 1), ("every turn during combat", None),
                               ("every turn in combat", None), ("every turn while stunned", None),
                               ("every turn on the world map", None), ("every turn under cover", None),
                               ("each day", 1), ("per round", 1)]:
            with self.subTest(phrase=phrase):
                data = ("Player gains health.\nThen player recovers health " + phrase + ".").encode()
                self.assertEqual(parent, ledger(data, "en")[1]["link"])
