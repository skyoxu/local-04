"""Score module contract and independent engine evidence, ADR-0033/35."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import unittest

if __package__:
    from .support import TOOL, cli, parse, read, write
else:
    from support import TOOL, cli, parse, read, write

from local_kb.admin_records import check_visual_record
from local_kb.admin_snapshot import validate_root
from local_kb.kinds.module import SCORE, validate
from local_kb.reopen import visual_status

ROOT = TOOL.parent
SOURCE = Path("entries/module/ui.score_display/0.1.0")
PROOF = Path("verifications/module/ui.score_display/0.1.0")


class ScoreTests(unittest.TestCase):
    def test_uac_01_open_independent_sources(self):
        p = cli("open", SCORE, root=ROOT)
        self.assertEqual(p.returncode, 0, p.stderr)
        entry = parse(p.stdout)["entry"]
        self.assertEqual(entry["path"], SOURCE.as_posix())
        for key in ("card_path", "check_path", "scene_path", "host_path"):
            self.assertIn((SOURCE / entry["details"][key]).as_posix(), entry["files"])
        self.assertNotIn("visual_status", entry)

    def test_uac_06_fixed_assets_and_licenses(self):
        data = read(ROOT / SOURCE / "entry.json")
        self.assertEqual(data["details"]["source_node"], "ScoreLabel")
        self.assertIn("2d/dodge_the_creeps/fonts/Xolonium-Regular.ttf", data["details"]["source_paths"])
        self.assertEqual(data["license"]["license"], "MIT AND OFL-1.1")
        for item in data["files"]:
            with self.subTest(item=item["path"]), self.assertRaisesRegex(ValueError, "files"):
                validate(dict(data, files=[f for f in data["files"] if f != item]))

    def test_uac_09_and_uac_16_windows_behavior_evidence(self):
        records = [read(p) for p in (ROOT / PROOF).glob("VR-*.json")]
        for mode in ("headless", "visual-capture"):
            record = next(r for r in records if r["run_mode"] == mode and r["result"] == "pass"
                          and r["evidence_level"] == "repo-verified")
            self.assertTrue(record["engine_version"].startswith("4.5.1.stable.mono."))
            self.assertEqual(record["os"], "Windows")
            details = record["details"]
            self.assertEqual(details["template_counts"], [1, 1, 2])
            self.assertEqual(details["transition"], [7, 9])
            self.assertEqual(details["repeated"], 7)
            self.assertEqual(details["connections"], 1)
            self.assertTrue(details["independent_import"] and details["released"] and details["isolated"])
            self.assertEqual(bool(record["attachments"]), mode == "visual-capture")

    def test_uac_17_query_gaps_and_input(self):
        p = cli("query", "--kind", "module", "--text", "ui.score_display", root=ROOT)
        candidate = parse(p.stdout)["candidates"][0]
        self.assertEqual(candidate["ref"], SCORE)
        self.assertEqual(candidate["facets"]["input"], "int")
        self.assertTrue(candidate["details"]["known_gaps"])
        for version, expected in (("4.5.0", "unmet_conditions"), ("4.5.1", "applicable")):
            p = cli("query", "--kind", "module", "--text", "ui.score_display", "--language",
                    "GDScript", "--godot-version", version, root=ROOT)
            data = parse(p.stdout)
            self.assertEqual(data["searched_scope"]["kind"], ["module"])
            self.assertEqual(data["searched_scope"]["snapshot_id"], data["snapshot_id"])
            self.assertEqual(data["candidates"][0]["compatibility"], expected)

    def test_visual_fixture_requires_evidence(self):
        for kind in ("visual-ref", "module"):
            row = dict(kind=kind, fixture=True)
            record = dict(evidence_level="repo-verified", result="pass", run_mode="visual-capture")
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "scene"):
                check_visual_record(ROOT, "", row, record)

    def test_visual_proof_must_match_archived_entry_and_scene(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for part in (SOURCE, PROOF):
                shutil.copytree(ROOT / part, root / part)
            row = validate_root(root)[0]["entries"][0]
            row["verification_summary"] = [x for x in row["verification_summary"] if x["run_mode"] == "headless"]
            self.assertIsNotNone(visual_status(row))
            file = next(p for p in (root / PROOF).glob("VR-*.json") if read(p)["run_mode"] == "visual-capture")
            vr = read(file)
            for key, value in (("scene", "missing.tscn"), ("state", "8"), ("entry_sha256", "0" * 64)):
                write(file, dict(vr, details={**vr["details"], key: value}))
                with self.subTest(field=key), self.assertRaises(ValueError):
                    validate_root(root)
            write(file, vr)
            (file.parent / vr["attachments"][0]["path"]).write_bytes(b"damaged")
            with self.assertRaisesRegex(ValueError, "PNG"):
                validate_root(root)
