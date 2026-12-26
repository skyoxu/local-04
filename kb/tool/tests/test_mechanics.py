"""Published choices remain a consumer concern, ADR-0033 and ADR-0034."""
from copy import deepcopy
from importlib import import_module
from pathlib import Path
import json
import shutil
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import TOOL, cli, read, write
else:
    from support import TOOL, cli, read, write


ROOT = TOOL.parent
SK = "mechanic-skeleton"
PRESET = "light-preset"
CARD = "skeleton.card_battle"
GRID = "skeleton.grid_explore"
TURN, MOVE = "\u56de\u5408", "\u79fb\u52a8"
COMBAT = "\u6218\u6597"
PIN = "3fabd417714e40ad28a75b86a47e04fdc19a4a94f2d4f77d16f3ce4628e78380"
AXES = {"space", "time", "input", "motion_physics", "camera", "integration", "loop",
        "resources_rules"}


class MechanicsTests(unittest.TestCase):
    def call(self, *args, **kwargs):
        result = cli(*args, root=ROOT, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_uac_05_tie_shows_reasons_and_distinct_progress_without_promotion(self):
        for text in (TURN + MOVE, "turn-based movement"):
            data = self.call("query", "--kind", SK, "--text", text)
            self.assertEqual(data["status"], "multiple")
            self.assertEqual(data["searched_scope"]["kind"], [SK])
            self.assertEqual(data["searched_count"], 2)
            pair = data["candidates"]
            self.assertEqual([c["id"] for c in pair], [CARD, GRID])
            self.assertEqual(pair[0]["score"], pair[1]["score"])
            for row in pair:
                self.assertEqual(row["lifecycle"], "candidate")
                self.assertIn("alias", row["reasons"])
                if text == TURN + MOVE:
                    self.assertTrue({TURN, MOVE} <= set(row["matched_tokens"]))
                details = row["details"]
                self.assertEqual(details["shared_terms"], [TURN, MOVE])
                self.assertEqual(details["progress_condition"], row["difference"])
                self.assertEqual(details["defaults"]["clock"], "turn")
                self.assertTrue(details["conflicts"])
                self.assertEqual(set(details["roles"]), {"primary", "secondary"})
                self.assertEqual(self.call("open", row["ref"])["entry"]["details"], details)
            self.assertIn("\u9009\u724c", pair[0]["difference"])
            self.assertIn("\u76ee\u6807\u683c", pair[1]["difference"])
            self.assertNotEqual(pair[0]["details"]["state_owner"], pair[1]["details"]["state_owner"])

    def test_uac_18_same_scope_camera_choices_are_alternatives(self):
        data = self.call("query", "--kind", PRESET, "--filter", "coverage_scope=" + COMBAT)
        self.assertEqual(data["searched_scope"]["filters"], {"coverage_scope": [COMBAT]})
        self.assertEqual(data["searched_scope"]["scope"], "public")
        self.assertEqual(data["searched_count"], 2)
        self.assertEqual({r["details"]["defaults"]["camera"] for r in data["candidates"]},
                         {"fixed", "focus"})
        for row in data["candidates"]:
            self.assertEqual(row["details"]["scope"], COMBAT)
            self.assertEqual(row["dependencies"], [CARD + "@0.1.0"])
            self.assertIn("\u4e8c\u9009\u4e00", row["details"]["coexistence"])
            self.assertFalse(row["facets"]["primary_eligible"])

    def test_uac_18_fixed_reopen_pins_dimensions_and_boundary(self):
        for kind, count in ((SK, 2), (PRESET, 3)):
            rows = self.call("query", "--kind", kind)["candidates"]
            self.assertEqual(len(rows), count)
            for row in rows:
                entry = self.call("open", row["ref"])["entry"]
                self.assertEqual(entry["provenance"]["revision"], PIN)
                d = entry["details"]
                self.assertEqual(set(d["dimensions"]), AXES)
                if kind == PRESET:
                    self.assertTrue(d["dependencies"] and d["conflicts"] and d["coexistence"])
                    self.assertIn("H1", d["design_boundary"])
                    self.assertIn("Camera2D", d["dimensions"]["camera"])
                    self.assertIn("\u63a9\u7801", d["dimensions"]["motion_physics"])

    def test_validation_rejects_single_dimension_and_repeated_axis(self):
        path = "entries/mechanic-skeleton/skeleton.card_battle/0.1.0/entry.json"
        with TemporaryDirectory() as temp:
            dest = Path(temp) / path
            shutil.copytree((ROOT / path).parent, dest.parent)
            row = read(dest)
            for dim in ({"space": "2D"}, {"time": "real time"}, dict.fromkeys(AXES, "2D")):
                row["details"]["dimensions"] = dim
                write(dest, row)
                result = cli("validate", root=temp, script="local_kb_admin.py")
                self.assertEqual(result.returncode, 1)
                self.assertIn(b"dimensions", result.stderr)

    def test_invalid_owner_roles_pins_and_conflict_descriptions_rejected(self):
        for kind, name, fields in [
                (SK, CARD, ["roles", "state_owner", "progress_condition"]),
                (PRESET, "preset.card_focus", ["coexistence", "dependencies", "design_boundary"])]:
            validate = import_module("local_kb.kinds." + kind).validate
            row = read(ROOT / "entries" / kind / name / "0.1.0/entry.json")
            for key in fields + ["scope", "defaults", "conflicts"]:
                bad = deepcopy(row)
                bad["details"][key] = " "
                with self.subTest(key=key), self.assertRaises(ValueError):
                    validate(bad)
            with self.assertRaises(ValueError):
                validate(dict(row, provenance={"path": "guide", "revision": "main"}))
            with self.assertRaises(ValueError):
                validate(dict(row, facets={"coverage_scope": "other"}))

    def test_distinct_candidate_counts(self):
        counts = self.call("stats", script="local_kb_admin.py")["counts"]
        self.assertEqual([counts["type-guide"], counts[SK], counts[PRESET]], [44, 2, 3])
        old = read(ROOT / "snapshots/kbs-37d24b2a17e12684/catalog.json")["entries"]
        prior = [sum(item["kind"] == kind for item in old) for kind in ("type-guide", SK, PRESET)]
        self.assertEqual(prior, [24, 2, 3])
