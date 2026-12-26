"""Regression probes for the five M00-independent repairs, ADR-0048/0049."""
from copy import deepcopy
import unittest

if __package__:
    from .support import TOOL, cli, parse
else:
    from support import TOOL, cli, parse

from local_kb.candidate_pack import GUIDE, SK, check_links, load_candidates, match_profile

ROOT = TOOL.parent
CURRENT = ROOT / "mechanics/v2"


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.header, cls.rows, cls.profiles, cls.links = load_candidates(ROOT)

    def command(self, *args):
        return cli(*args, root=ROOT, script="mechanic_candidates.py")

    def key(self, name):
        return next(ref for ref, row in self.rows.items() if row["id"] == "skeleton." + name)

    def test_rule_text_marks_rejection(self):
        added = [r for r in self.rows.values() if "profile" in r["details"]]
        self.assertEqual(len(added), 9)
        for row in added:
            with self.subTest(ref=row["ref"]):
                details = row["details"]
                rejected = details["profile"]["resources_rules"]["on_reject"]
                self.assertIn("\u62d2\u7edd\u65f6" + rejected, details["dimensions"]["resources_rules"])

    def test_reset_distinct_from_respawn(self):
        for name, retain in [("third_person", "checkpoints"), ("circuit_drive", "laps"),
                             ("platform_jump", "checkpoint")]:
            loop = self.profiles[self.key(name)]["loop"]
            self.assertIn("respawn", loop)
            self.assertIn(retain, loop["respawn"]["preserve"])
            self.assertIn(retain, loop["restart"]["restore"])

    def test_mismatched_defaults_and_state(self):
        ref = self.key("platform_jump")
        for axis, key, value in [("camera", "mode", "fixed"), ("input", "owner", "foreign"),
                                 ("integration", "order", ["enable_input"]),
                                 ("integration", "order", ["restore_state", "mount_resources",
                                  "bind_events", "setup_camera", "enable_input"])]:
            with self.subTest(axis=axis, key=key):
                data = deepcopy(self.profiles[ref])
                data[axis][key] = value
                with self.assertRaises(ValueError):
                    match_profile(self.rows[ref], data)
        for name, bad in [("platform_jump", "Vector3"), ("third_person", "Vector2")]:
            ref = self.key(name)
            data = deepcopy(self.profiles[ref])
            next(s for s in data["integration"]["state"] if s["name"] == "position")["type"] = bad
            with self.assertRaises(ValueError):
                match_profile(self.rows[ref], data)

    def test_preset_owner(self):
        ref = "preset.card_battle@0.1.0"
        data = deepcopy(self.profiles[ref])
        data["integration"]["owner"] = "grid_explore"
        with self.assertRaises(ValueError):
            match_profile(self.rows[ref], data)

    def validate_links(self, links):
        guides = {k: r for k, r in self.rows.items() if r["kind"] == GUIDE}
        skeletons = {k for k, r in self.rows.items() if r["kind"] == SK}
        check_links(links, guides, skeletons)

    def test_movement_cannot_be_rhythm(self):
        links = deepcopy(self.links)
        links[0]["skeleton"] = self.key("beat_window")
        with self.assertRaises(ValueError):
            self.validate_links(links)

    def test_actual_guide_anchors(self):
        for guide, name, section in [("sandbox", "grid_place", "Creation Tools"),
                                     ("sports", "topdown_move", "Physics and Realism")]:
            row = next(a for a in self.links if a["guide"] == guide + "@0.1.0" and
                       a["skeleton"] == self.key(name))
            self.assertEqual(row["section"], section)
        self.assertTrue(all("basis" in a and "anchor" in a for a in self.links))

    def test_cli_scope_and_constraints(self):
        for ref, row in self.rows.items():
            if row["kind"] != "light-preset":
                continue
            opened = parse(self.command("open", ref).stdout)
            self.assertEqual(opened.get("scope"), row["details"]["scope"])
            self.assertEqual(opened["dependencies"], row["dependencies"])
            self.assertEqual(opened["host_dependencies"], row["details"]["dependencies"])
            for key in ("coexistence", "design_boundary", "integration_order", "conflicts"):
                self.assertEqual(opened[key], row["details"][key])
            self.assertFalse(opened["h2_eligible"])

    def test_legacy_pins_and_wrong_version(self):
        original = self.command("verify", "--package-version", "1.0.0")
        self.assertEqual(original.returncode, 0, original.stderr)
        old = parse(original.stdout)
        self.assertEqual(old["manifest_sha256"],
                         "6a2172b71302ea23d120ba251c03f70e418eed5e3cfd88a0aca8a65592a25308")
        self.assertFalse(old["h2_eligible"])
        self.assertEqual(self.header["version"], "2.0.0")
        legacy = "skeleton.platform_jump@0.1.0"
        for ref, package in [(legacy, "2.0.0"), (self.key("platform_jump"), "1.0.0")]:
            result = self.command("open", ref, "--package-version", package)
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"unknown fixed candidate", result.stderr)
        ok = self.command("open", legacy, "--package-version", "1.0.0")
        self.assertEqual(parse(ok.stdout)["ref"], legacy)

    def test_unreviewed_changes_fail(self):
        for key, value in [("basis", "direct"), ("section", "Run Structure"),
                           ("anchor", "unrelated")]:
            links = deepcopy(self.links)
            edge = next(a for a in links if a["guide"] == "roguelike@0.1.0"
                        and a["skeleton"] == self.key("grid_explore"))
            self.assertEqual(edge["basis"], "inferred")
            edge[key] = value
            with self.assertRaisesRegex(ValueError, "unreviewed"):
                self.validate_links(links)
        self.validate_links(self.links)
        with self.assertRaisesRegex(ValueError, "reviewed links missing"):
            self.validate_links(self.links[1:])

    def test_recovery_partitions(self):
        for ref, profile in self.profiles.items():
            fields = {a["name"] for a in profile["integration"]["state"]}
            for data in (profile["loop"]["restart"], profile["loop"]["respawn"],
                         profile["resources_rules"]["reset"]):
                self.assertCountEqual(data["restore"] + data["preserve"], fields)
            self.assertFalse(profile["loop"]["restart"]["preserve"])
            bad = deepcopy(profile)
            bad["loop"]["restart"]["preserve"].append(next(iter(fields)))
            with self.assertRaisesRegex(ValueError, "partition"):
                match_profile(self.rows[ref], bad)
        ref = self.key("third_person")
        bad = deepcopy(self.profiles[ref])
        recovery = bad["loop"]["respawn"]
        recovery["restore"].extend(recovery["preserve"])
        recovery["preserve"].clear()
        with self.assertRaisesRegex(ValueError, "checkpoint progress"):
            match_profile(self.rows[ref], bad)

    def test_preset_dependency_mismatch(self):
        from local_kb.mechanic_revision import check_preset
        ref = "preset.card_focus@0.1.0"
        bad = deepcopy(self.profiles[ref])
        bad["input"]["owner"] = bad["integration"]["owner"] = "grid_explore"
        with self.assertRaisesRegex(ValueError, "preset owner"):
            match_profile(self.rows[ref], bad)
        bad_row = dict(self.rows[ref], dependencies=["skeleton.grid_explore@0.1.0"])
        with self.assertRaisesRegex(ValueError, "preset scope"):
            check_preset(bad_row, self.rows, self.profiles)

    def test_prose_drift_and_invalid_coordinates(self):
        from local_kb.mechanic_revision import check_text
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from local_kb.paths import directory
        row = self.rows[self.key("aim_evade")]
        broken = deepcopy(row)
        broken["details"]["dimensions"]["resources_rules"] = "No cost"
        with self.assertRaisesRegex(ValueError, "prose"):
            check_text(CURRENT, broken)
        with TemporaryDirectory() as temp:
            path = Path(temp) / directory(row) / "body.md"
            path.parent.mkdir(parents=True)
            data = (CURRENT / directory(row) / "body.md").read_text(encoding="utf-8")
            path.write_text(data.replace(row["details"]["profile"]["resources_rules"]["on_reject"],
                                         "wrong"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "prose"):
                check_text(Path(temp), row)
        bad = deepcopy(self.profiles[row["ref"]])
        bad["integration"]["events"][0]["args"][0]["type"] = "Vector3"
        with self.assertRaisesRegex(ValueError, "vector dimension"):
            match_profile(row, bad)

    def test_fixed_reference_isolation(self):
        for ref, row in self.rows.items():
            if "profile" not in row["details"]:
                continue
            result = cli("open", ref, root=ROOT)
            self.assertEqual(result.returncode, 4, result.stderr)
            self.assertEqual(parse(result.stdout)["status"], "id_missing")
        self.assertFalse(self.header["h2_eligible"])
