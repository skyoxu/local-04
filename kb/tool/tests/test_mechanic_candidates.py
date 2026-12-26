"""Offline typed candidates, ADR-0033 and ADR-0048."""
from copy import deepcopy
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import TOOL, cli, parse, write
else:
    from support import TOOL, cli, parse, write

ROOT = TOOL.parent
PACK = ROOT / "mechanics/v2"
GRID = "skeleton.grid_explore@0.1.0"
PLATFORM = "skeleton.platform_jump@0.2.0"


class CandidateTests(unittest.TestCase):
    def command(self, *args):
        return cli(*args, "--package-version", "2.0.0", root=ROOT, script="mechanic_candidates.py")

    def test_counts(self):
        r = self.command("verify")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = parse(r.stdout)
        self.assertEqual((data["guides"], data["skeletons"], data["presets"]), (24, 11, 3))
        self.assertFalse(data["h2_eligible"])

    def test_published_scope_and_default_unchanged(self):
        r = cli("query", "--kind", "mechanic-skeleton", root=ROOT)
        data = parse(r.stdout)["candidates"]
        self.assertEqual({a["ref"] for a in data}, {GRID, "skeleton.card_battle@0.1.0"})
        self.assertTrue(all(a["lifecycle"] == "candidate" for a in data))
        self.assertNotEqual(cli("open", PLATFORM, root=ROOT).returncode, 0)

    def test_bidirectional_links(self):
        direct = parse(self.command("guide", "action-platformer@0.1.0").stdout)
        reverse = parse(self.command("open", PLATFORM).stdout)
        self.assertIn(PLATFORM, {a["skeleton"] for a in direct["links"]})
        self.assertGreater(len(direct["links"]), 1)
        self.assertIn("action-platformer@0.1.0", {a["guide"] for a in reverse["links"]})
        self.assertGreater(len(reverse["links"]), 1)
        self.assertEqual(reverse["lifecycle"], "candidate")
        self.assertFalse(reverse["h2_eligible"])
        self.assertNotEqual(self.command("open", "skeleton.platform_jump@9.0.0").returncode, 0)
        self.assertNotEqual(self.command("guide", "missing@0.1.0").returncode, 0)

    def test_query_filters_without_default_selection(self):
        for field, value, expected in (("dimension", "3D", "third_person"),
                                       ("perspective", "side", "platform_jump"),
                                       ("clock", "turn", "grid_explore"),
                                       ("backend", "godot_2d", "aim_evade"),
                                       ("topology", "continuous", "topdown_move"),
                                       ("camera", "fixed", "card_battle")):
            with self.subTest(field=field):
                result = parse(self.command("filter", "--" + field, value).stdout)
                version = "0.1.0" if expected in {"grid_explore", "card_battle"} else "0.2.0"
                self.assertIn(f"skeleton.{expected}@{version}", {r["ref"] for r in result["matches"]})
                self.assertFalse(result["h2_eligible"])
        result = self.command("filter", "--dimension", "3D", "--clock", "turn")
        self.assertEqual(parse(result.stdout)["matches"], [])

    def test_every_fixed_record(self):
        from local_kb.candidate_pack import load_candidates
        from local_kb.kinds.mechanics import DIMENSIONS
        header, entries, profiles, links = load_candidates(ROOT)
        self.assertFalse(header["h2_eligible"])
        self.assertEqual(len(entries), 38)
        self.assertEqual(len(links), 40)
        self.assertEqual(len(profiles), 14)
        for ref, profile in profiles.items():
            self.assertEqual(set(profile), DIMENSIONS)
            self.assertEqual(entries[ref]["lifecycle"], "candidate")
        self.assertEqual(profiles[GRID]["space"]["cell_size"], 32)
        self.assertEqual(profiles[PLATFORM]["time"]["fixed_hz"], 60)
        self.assertEqual(profiles["preset.card_focus@0.1.0"]["camera"]["zoom"], 1.25)
        self.assertEqual(profiles["skeleton.third_person@0.2.0"]["space"]["unit"], "m")

    def test_bad_profiles(self):
        from local_kb.mechanic_profile import validate_profile
        source = parse(self.command("open", PLATFORM).stdout)["profile"]
        for axis in source:
            bad = deepcopy(source)
            del bad[axis]
            with self.assertRaises(ValueError):
                validate_profile(bad)
        for axis, name, value in [
            ("space", "unit", "m"), ("space", "cell_size", 16),
            ("time", "fixed_hz", 0), ("time", "fixed_hz", False),
            ("time", "fixed_hz", "not_applicable"), ("camera", "zoom", -1),
            ("input", "bindings", []), ("integration", "actions", ["orphan"]),
            ("motion_physics", "gravity", "not_applicable"), ("motion_physics", "ground", "not_applicable"),
            ("motion_physics", "body", "CharacterBody3D"), ("motion_physics", "mask", -1),
            ("resources_rules", "resource", "absent"), ("loop", "decision", " "),
            ("integration", "order", ["enable_input", "bind_events"]),
            ("integration", "slots", []), ("integration", "events", [{"name": "bad"}]),
            ("integration", "state", [{"name": "a", "type": "Variant"}]),
        ]:
            with self.subTest(axis=axis, name=name, value=value):
                bad = deepcopy(source)
                bad[axis][name] = value
                with self.assertRaises(ValueError):
                    validate_profile(bad)
        source["motion_physics"]["gravity"] = "unknown"
        validate_profile(source)

    def test_untrusted_links(self):
        from local_kb.candidate_pack import load_candidates, check_links, SK, GUIDE
        _, rows, _, links = load_candidates(ROOT)
        guides = {k: v for k, v in rows.items() if v["kind"] == GUIDE}
        skeletons = {k for k, v in rows.items() if v["kind"] == SK}
        for key, value in [("guide", GRID), ("skeleton", "preset.card_focus@0.1.0"),
                           ("skeleton", "skeleton.platform_jump@9.0.0"), ("section", "Unknown"),
                           ("condition", ""), ("limit", " "), ("h2_eligible", True)]:
            with self.subTest(field=key):
                with self.assertRaises(ValueError):
                    check_links([dict(links[0], **{key: value}), *links[1:]], guides, skeletons)
        for bad in [links[:-1], links + links[:1], [a for a in links if a["skeleton"] != PLATFORM]]:
            with self.assertRaises(ValueError):
                check_links(bad, guides, skeletons)

    def test_digest_failures(self):
        from local_kb.candidate_pack import load_sources
        from pathlib import Path
        import shutil
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "pack"
            shutil.copytree(PACK, folder)
            for path in ["links.json", "profiles.json", "manifest.json",
                         "entries/mechanic-skeleton/skeleton.platform_jump/0.2.0/body.md"]:
                file = folder / path
                original = file.read_bytes()
                file.write_bytes(original + b" ")
                with self.assertRaises(ValueError):
                    load_sources(ROOT, folder)
                file.write_bytes(original)
            write(folder / "extra.json", {})
            with self.assertRaisesRegex(ValueError, "inventory"):
                load_sources(ROOT, folder)
