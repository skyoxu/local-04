"""Offline archive identity, alignment and fixed ranking. ADR-0043/0044/0045."""
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v225"))
import sol_score225 as sol


class SolArchiveTests(unittest.TestCase):
    def test_archive_binds_each_turn_and_unmodified_utf8_answer(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            texts, objects = [], []
            for i, name in enumerate(("main", *sol.ORDER)):
                data = f"{name}\n\u00e9 "
                case = dict(name=name, text=data, sha256=sha256(data.encode()).hexdigest(),
                            turnId=f"turn-{i}", threadId=f"thread-{i}")
                raw = json.dumps(case if i else {"sourceFinal": data}).encode()
                (folder / f"{i:02}.json").write_bytes(raw)
                (folder / f"{i:02}.txt").write_bytes(data.encode())
                objects.append(sha256(raw).hexdigest())
                if i:
                    texts.append(case["sha256"])
            with patch.object(sol, "ARCHIVE", sha256("".join(objects).encode()).hexdigest()), \
                    patch.object(sol, "ANSWERS", sha256("".join(texts).encode()).hexdigest()):
                self.assertEqual(list(sol.ORDER), list(sol.archive(folder)))
                path = folder / "02.txt"
                initial = path.read_bytes()
                for replacement in (initial + b"\n", initial.strip(), (folder / "10.txt").read_bytes()):
                    path.write_bytes(replacement)
                    with self.assertRaisesRegex(ValueError, "response"):
                        sol.archive(folder)
                path.write_bytes(initial)
                for name in ("08.txt", "08.json"):
                    missing = folder / name
                    original = missing.read_bytes()
                    missing.unlink()
                    with self.assertRaisesRegex(FileNotFoundError, name):
                        sol.archive(folder)
                    missing.write_bytes(original)
                obj = folder / "02.json"
                obj.write_bytes(obj.read_bytes().replace(b"turn-2", b"turn-3"))
                with self.assertRaisesRegex(ValueError, "handoff"):
                    sol.archive(folder)

    def test_missing_response_rejects_report_creation_and_check(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "result.json"
            previous = b'{"historical": true}'
            for check in (False, True):
                if check:
                    dest.write_bytes(previous)
                err = io.StringIO()
                with patch.object(sol.sys, "stderr", err), patch.object(
                        sol, "scope", side_effect=FileNotFoundError("08.txt")):
                    with self.assertRaisesRegex(FileNotFoundError, "08.txt"):
                        sol.main([str(root), str(dest)] + (["--check"] if check else []))
                self.assertEqual({"status": "missing", "file": "08.txt"}, json.loads(err.getvalue()))
                if check:
                    self.assertEqual(previous, dest.read_bytes())
                else:
                    self.assertFalse(dest.exists())

    def test_selected_tags_require_exact_right_padding_and_order(self):
        self.assertEqual({2: "E", 5: "N"}, sol.align([5, 2], "EN" + "Z"*22))
        for numbers, tags in [([2, 2], "EN"), ([2], "EN"), ([1, 2, 3], "EN"), ([2, 5], "EZC"),
                              ([1, 2], "ES"), ([1, True], "EN"), ([0], "C")]:
            with self.subTest(numbers=numbers, tags=tags), self.assertRaises(ValueError):
                sol.align(numbers, tags.ljust(24, "Z"))

    def test_promote_stably_keeps_evidence_and_rejects_unknown_lines(self):
        rows = [dict(id=n, lines=[1, 2] if n in (4, 22) else [1], score=30-n) for n in range(30)]
        original = json.dumps(rows)
        ordered = sol.prioritize(rows, {1: "U", 2: "C"})
        self.assertEqual([rows[4], rows[22]] + [r for r in rows if r["lines"] == [1]], ordered)
        self.assertEqual(original, json.dumps(rows))
        for plan, tags in [(rows[:-1], {1: "U", 2: "C"}), (rows, {1: "X"}),
                           (rows[1:] + [rows[1]], {1: "U", 2: "C"})]:
            with self.assertRaises(ValueError):
                sol.prioritize(plan, tags)

    def test_only_round_two_accepts_right_padding(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "answers"
            p.write_text("en01 EEEEEE EEEEEE EEEEEE EEEEEZ", encoding="utf-8", newline="\n")
            self.assertEqual("E"*23+"Z", sol.selected_answers(p, ["en01"])["en01"])
            with self.assertRaises(ValueError):
                sol.read_answers(p, ["en01"])
            with self.assertRaises(ValueError):
                sol.selected_answers(p, ["zh01"])

    def test_field_answers_cannot_move_to_another_document(self):
        labels = [({"lang": "en"}, 1, "Player runs", [[0, 6], None, [7, 11], None], "prompt")]
        with TemporaryDirectory() as tmp, patch.object(sol, "panel_data", return_value=(b"", labels)):
            p = Path(tmp) / "fields"
            p.write_bytes(b"01 Player|-|runs|-")
            result = sol.fields(p, "extract")["en"]
            self.assertEqual((2, 2), (result["exact"], result["hit"]))
            p.write_bytes(b"02 Player|-|runs|-")
            with self.assertRaisesRegex(ValueError, "order"):
                sol.fields(p, "extract")
