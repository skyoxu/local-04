"""Cross-chain votes and immutable round receipts. ADR-0043/0044/0045."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v225"))
from generator225 import PASSES, binding, canonical, prompts
from generate225 import Projection, hashfile, journal
from selection225 import aggregate
import field_score225 as fields
import profile225 as profile


class VoteTests(unittest.TestCase):
    def test_weak_original_repeated_after_a_stronger_continuation(self):
        from topology225 import ledger
        original = "Player gains health."
        texts = [original, "Then player recovers health.", original]
        rows = ledger("\n".join(texts).encode(), "en")
        self.assertEqual([None, 1, None], [r["link"] for r in rows])
        parts = [dict(line=n, literal=q, final=ids, routes=[dict(dense=[], lexical=[])])
                 for n, (q, ids) in enumerate(zip(texts, [["y", "x"], ["x"], ["y", "x"]]), 1)]
        for count in (2, 3):
            result = next(r for r in aggregate(parts[:count], rows) if r["id"] == "x")
            self.assertEqual(dict(id="x", lines=[2], score=.25), result)

    def test_weak_copy_across_chains_cannot_become_an_extra_vote(self):
        rows = [{"link": None}, {"link": 1}, {"link": None}, {"link": 3}]
        route = dict(lexical=[], dense=[])
        parts = [dict(line=n, literal=q, final=ids, routes=[route]) for n, q, ids in [
            (1, "strong", ["x", "y"]), (2, "copy", ["z", "x"]),
            (3, "other", ["y"]), (4, "copy", ["z", "x"])]]
        for order in (parts, parts[::-1]):
            for weights in ((1, .20, .10), (1, .10, .05)):
                ranked = {r["id"]: r for r in aggregate(order, rows, weights)}
                self.assertEqual([1], ranked["x"]["lines"])
                self.assertEqual(.25, ranked["x"]["score"])
                self.assertEqual([3, 1], ranked["y"]["lines"])
                self.assertEqual([2], ranked["z"]["lines"])
        rows[3]["cadence"] = [["turn"]]
        by_id = {r["id"]: r["lines"] for r in aggregate(parts, rows)}
        self.assertEqual([1, 4], by_id["x"])

    def test_transitive_duplicates_keep_the_actual_strongest_line(self):
        rows = [{"link": None}, {"link": None}, {"link": 2}, {"link": None}, {"link": 4}]
        parts = [dict(line=n, literal=q, final=["x"], routes=[dict(
            dense=["x"], lexical=["x"] if n == 5 else [])])
                 for n, q in enumerate(("a", "a", "b", "b", "c"), 1)]
        self.assertEqual([dict(id="x", lines=[5], score=.375)], aggregate(parts, rows))


    def test_equal_inherited_periods_join_across_different_introducers(self):
        from topology225 import ledger
        text = "Player gains health every turn.\nThen player recovers health."
        for period in ("each turn", "per turn", "every second"):
            lines = (text + "\n" + text.replace("every turn", period)).splitlines()
            rows = ledger("\n".join(lines).encode(), "en")
            self.assertEqual([None, 1, None, 3], [row["link"] for row in rows])
            self.assertNotEqual(rows[1]["cadence"], rows[3]["cadence"])
            parts = [dict(line=n, literal=q, final=["x"] if n % 2 else ["y", "x"],
                          routes=[dict(lexical=[], dense=[])]) for n, q in enumerate(lines, 1)]
            for weights in ((1, .20, .10), (1, .10, .05)):
                with self.subTest(period=period, weights=weights):
                    x = next(r for r in aggregate(parts, rows, weights) if r["id"] == "x")
                    expected = [1, 3] if period == "every second" else [1]
                    self.assertEqual(expected, x["lines"])
                    self.assertEqual(.25 * (1 + weights[1]) if len(expected) == 2 else .25, x["score"])


class ReceiptTests(unittest.TestCase):
    def exercise(self, operation, root, changed, replay):
        if replay:
            operation(False, False)
            operation(True, False)
        with self.assertRaisesRegex(ValueError, "changed|drift"):
            with journal(root / "attempt"):
                operation(replay, True)
        self.assertTrue(changed.is_file())
        self.assertIn('"failed"', (root / "attempt").read_text(encoding="utf-8"))
        if not replay:
            self.assertFalse((root / "complete.json").exists())

    def test_audit_cannot_start_before_both_extract_receipts_are_frozen(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = SimpleNamespace(folder=root, main=root, model=root)
            batches, completed, reopens = [], [], []

            def observed(folder, args, lang, task, *rest):
                (reopens if rest[-1] else completed).append((lang, task))
                return {}, {}

            def submit(func, pairs):
                batch = list(pairs)
                self.assertEqual(completed, [p for group in batches for p in group])
                batches.append(batch)
                return map(func, batch)

            reference = Projection({}, "sample")
            with patch.object(profile, "verified", return_value=reference), \
                    patch.object(profile, "fixed", return_value=[]), \
                    patch.object(profile, "ThreadPoolExecutor") as pool, \
                    patch.object(profile, "profile_run", side_effect=observed):
                pool.return_value.__enter__.return_value.map.side_effect = submit
                profile.run(args, False)
            expected = [[(lang, task) for lang in ("zh", "en")] for task in PASSES]
            self.assertEqual(expected, batches)
            self.assertEqual(sum(expected, []), reopens)

    def test_late_generation_validation_failure_is_not_complete(self):
        import generate225 as generation

        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "batch"
            meta = {"samples": []}
            with patch.object(generation, "fields", side_effect=[meta, meta, meta, ValueError("drift")]), \
                    patch.object(generation, "outputs", return_value={}), \
                    patch.object(generation.subprocess, "run", return_value=SimpleNamespace(returncode=0)):
                with self.assertRaisesRegex(ValueError, "drift"):
                    generation.collect(out, out)
                self.assertIn('"failed"', (out / "progress").read_text(encoding="utf-8").splitlines()[-1])

    def test_failed_observation_seal_is_not_complete(self):
        import measure225 as measure

        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "batch"
            original = measure.save

            def save(path, data):
                if path.name == "sealed.json":
                    raise OSError("full")
                original(path, data)

            def emitted(tag, cmd, run, payload):
                if run:
                    tag.with_suffix(".exit").write_bytes(b"receipt")
                    tag.with_suffix(".jsonl").write_bytes(b"{}\n")
                return tag.with_suffix(".jsonl").read_bytes()

            with patch.object(measure, "save", side_effect=save), patch.object(measure, "validate_e5"), \
                    patch.object(measure, "inputs", return_value=([], b"", [1], None)), \
                    patch.object(measure, "emitted", side_effect=emitted):
                with self.assertRaisesRegex(OSError, "full"):
                    measure.collect(out, out, {})
                self.assertIn('"failed"', (out / "progress").read_text(encoding="utf-8").splitlines()[-1])

    def test_outer_inputs_are_rechecked_after_reopening_receipts(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = SimpleNamespace(main=root, model=root, folder=root)
            reopened = set()

            def profile_read(*args):
                if args[-1]:
                    reopened.add("profile")
                return {}, {}

            def field_read(*args):
                if args[-1]:
                    reopened.add("field")
                return [], {}, {}

            def stamp(*args):
                return Projection({}, "changed" if "profile" in reopened else "original")

            with patch.object(profile, "verified", side_effect=stamp), \
                    patch.object(profile, "fixed", return_value=[]), \
                    patch.object(profile, "profile_run", side_effect=profile_read):
                with self.assertRaisesRegex(ValueError, "changed"):
                    profile.run(args, False)
            with patch.object(fields, "model_files", side_effect=lambda _: "field" in reopened), \
                    patch.object(fields, "fixed", return_value=[]), \
                    patch.object(fields, "panel_data", return_value=(b"", [])), \
                    patch.object(fields, "run_once", side_effect=field_read):
                with self.assertRaisesRegex(ValueError, "drift"):
                    fields.execute(root, root, False)
            self.assertFalse((root / "complete.json").exists())

    def test_generation_cannot_reseal_an_earlier_body_and_exit_pair(self):
        import generate225 as generation

        for changed in (False, True):
            with self.subTest(changed=changed), TemporaryDirectory() as tmp:
                out = Path(tmp) / "batch"
                meta = {"samples": []}

                def worker(cmd, **kw):
                    if changed and cmd[-1] == "audit":
                        body = out / "extract.jsonl"
                        receipt = out / "extract.exit"
                        body.write_bytes(b"other\n")
                        data = json.loads(receipt.read_bytes())
                        data["output"] = hashfile(body)
                        receipt.write_bytes(canonical(data).encode())
                    return SimpleNamespace(returncode=0)

                with patch.object(generation, "fields", return_value=meta), \
                        patch.object(generation, "outputs", return_value={}), \
                        patch.object(generation.subprocess, "run", side_effect=worker):
                    if not changed:
                        generation.collect(out, out)
                        generation.verified(out, out)
                        continue
                    with self.assertRaisesRegex(ValueError, "changed"):
                        generation.collect(out, out)
                    self.assertFalse((out / "sealed.json").exists())
                    self.assertIn('"failed"', (out / "progress").read_text(encoding="utf-8"))

    def test_field_reopens_first_input_before_acceptance(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            record = []

            def panel(task):
                record.append(task)
                return (b"other" if len(record) > 2 else b"original"), []

            def replay(root, model, task, payload, check):
                return [], {"input": payload.decode()}, {}

            with patch.object(fields, "fixed", return_value=[]), \
                    patch.object(fields, "model_files", return_value={}), \
                    patch.object(fields, "panel_data", side_effect=panel), \
                    patch.object(fields, "run_once", side_effect=replay):
                with self.assertRaisesRegex(ValueError, "changed|drift"):
                    fields.execute(folder, folder, False)
            self.assertFalse((folder / "complete.json").exists())

    def alter(self, target, mode):
        if mode == "persistent":
            target.write_bytes(b"changed")
        elif mode == "rewrite":
            before = target.read_bytes()
            target.write_bytes(b"changed")
            target.write_bytes(before)
        elif mode == "replace":
            before = target.with_suffix(".before")
            other = target.with_suffix(".other")
            other.write_bytes(b"changed")
            target.replace(before)
            try:
                other.replace(target)
            finally:
                before.replace(target)

    def test_field_receipt_cannot_change_during_audit(self):
        self.check_field("persistent")

    def test_field_rejects_transient_edits_during_audit(self):
        for mode in ("rewrite", "replace"):
            with self.subTest(operation=mode):
                self.check_field(mode)

    def check_field(self, mode):
        for replay in (False, True):
            for suffix in (".exit", ".jsonl", ".stderr"):
                with self.subTest(replay=replay, suffix=suffix), TemporaryDirectory() as tmp:
                    folder = Path(tmp)
                    target = folder / ("extract" + suffix)

                    def worker(cmd, **kw):
                        row = dict(task=cmd[-1], answer="player|-|-|-", cpu=1, wall=2,
                                   prompt=sha256(cmd[-1].encode()).hexdigest())
                        kw["stdout"].write((canonical(row) + "\n").encode())
                        return SimpleNamespace(returncode=0)

                    def run(check_only, change):
                        def data(task):
                            if change and task == "audit":
                                self.alter(target, mode)
                            item = {"lang": "en", "sha256": "source"}
                            return task.encode(), [(item, 1, "player", [[0, 6]] + [None]*3, task)]
                        with patch.object(fields, "fixed", return_value=[]), \
                                patch.object(fields, "model_files", return_value={}), \
                                patch.object(fields, "panel_data", side_effect=data), \
                                patch.object(fields.subprocess, "run", side_effect=worker):
                            fields.execute(folder, folder, check_only)

                    self.exercise(run, folder, target, replay)

    def test_profile_receipt_cannot_change_during_audit(self):
        self.check_profile("persistent")

    def test_profile_rejects_transient_edits_during_audit(self):
        for mode in ("rewrite", "replace"):
            with self.subTest(operation=mode):
                self.check_profile(mode)

    def check_profile(self, mode):
        for replay in (False, True):
            for name in ("receipt.json", "extract.jsonl", "diagnostic"):
                with self.subTest(replay=replay, name=name), TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    target = root / "zh-extract" / name
                    args = SimpleNamespace(main=root, model=root, folder=root)
                    path = root / "source.md"
                    text = "Player gains health."
                    path.write_bytes(text.encode())
                    rev = hashfile(path)
                    cases = [dict(lang=k, path=str(path), sha256=rev) for k in ("zh", "en")]
                    reference = Projection({rev: {k: {1: "E"} for k in PASSES}}, "fixture")
                    for task in PASSES:
                        (root / (task + ".stderr")).write_bytes(b"")

                    def worker(cmd, **kw):
                        task = cmd[-2]
                        numbers, prompt = next(prompts(text, task))
                        row = {"source": rev, "pass": task, "cpu": 1, "seconds": 1,
                               "peak_mib": 2, "blocks": [dict(binding=binding(numbers, prompt),
                                                            answer="1E", input=80, output=3)]}
                        kw["stdout"].write((canonical(row) + "\n").encode())
                        return SimpleNamespace(returncode=0)

                    original = profile.profile_run

                    def run(check_only, change):
                        def observe(folder, args, lang, task, *rest):
                            if change and (lang, task) == ("zh", "audit"):
                                self.alter(target, mode)
                            return original(folder, args, lang, task, *rest)

                        with patch.object(profile, "monotonic", side_effect=range(8)), \
                                patch.object(profile, "verified", return_value=reference), \
                                patch.object(profile, "fixed", return_value=cases), \
                                patch.object(profile, "profile_run", side_effect=observe), \
                                patch.object(profile, "ThreadPoolExecutor", return_value=ThreadPoolExecutor(1)), \
                                patch.object(profile.subprocess, "run", side_effect=worker):
                            profile.run(args, check_only)

                    self.exercise(run, root, target, replay)

    def test_receipt_protection_allows_readers_and_releases_handles(self):
        from generate225 import receipt_guard

        with TemporaryDirectory() as tmp:
            target, other = Path(tmp) / "receipt", Path(tmp) / "other"
            target.write_bytes(b"original")
            other.write_bytes(b"substitute")
            known = {target: hashfile(target)}
            with receipt_guard() as (hold, verify):
                hold(known)
                self.assertEqual(b"original", target.read_bytes())
                if sys.platform == "win32":
                    with self.assertRaises(PermissionError):
                        target.write_bytes(b"changed")
                    with self.assertRaises(PermissionError):
                        other.replace(target)
                self.assertEqual(b"original", target.read_bytes())
                verify()
            other.replace(target)
            self.assertEqual(b"substitute", target.read_bytes())
            with self.assertRaisesRegex(ValueError, "changed"):
                with receipt_guard() as (hold, _):
                    hold(known)
            target.write_bytes(b"released")
