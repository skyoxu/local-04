"""Guide enrichment and candidate graph regressions. ADR-0033/48/51."""
import unittest
import shutil
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from .support import TOOL, cli, parse
else:
    from support import TOOL, cli, parse

from local_kb.admin_readonly import export_readonly
from local_kb.catalog import load_catalog
from local_kb.expanded_candidates import load_expanded, trace, check_links
from local_kb.guide_projection import check_card
from local_kb.mechanic_profile import validate_profile

ROOT = TOOL.parent
LABELS = parse((ROOT / "mechanics/v3/steam.json").read_bytes())["labels"]


class ExpansionTests(unittest.TestCase):
    def query(self, *args):
        r = cli("query", "--kind", "type-guide", *args, root=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        return parse(r.stdout)["candidates"]

    def test_bilingual_entry(self):
        self.assertIn("rpg", [x["id"] for x in self.query("--text", "\u89d2\u8272\u626e\u6f14")])
        self.assertFalse(self.query("--text", "unlisted-fixture-type-0791"))

    def test_candidate_scope(self):
        r = cli("verify", "--package-version", "3.0.0", root=ROOT, script="mechanic_candidates.py")
        data = parse(r.stdout)
        self.assertEqual((data["guides"], data["skeletons"]), (44, 27))
        self.assertFalse(data["h2_eligible"])


    def test_bilingual_steam_map(self):
        for zh, en in LABELS.items():
            with self.subTest(genre=en):
                expected = {x["ref"] for x in self.query("--filter", "steam_genre=" + en, "--limit", "50")}
                self.assertTrue(expected)
                for name in (zh, en):
                    found = {x["ref"] for x in self.query("--text", name, "--limit", "50")}
                    self.assertLessEqual(expected, found)
        for label, guide in [("FPS", "first-person-shooter"), ("\u8089\u9e3d", "roguelike"),
                             ("4X", "grand-strategy"), ("Tabletop", "board-game")]:
            self.assertIn(guide, {x["id"] for x in self.query("--text", label)})
        self.assertFalse(self.query("--filter", "primary_eligible=true"))

    def test_editorial_and_original_boundaries(self):
        current = load_catalog(ROOT)
        previous = load_catalog(ROOT, "kbs-37d24b2a17e12684")
        before = {x["ref"]: x for x in previous["entries"]}
        fields = guides = added = 0
        for row in current["entries"]:
            prior = before.get(row["ref"])
            if row["kind"] != "type-guide":
                self.assertEqual(row, prior)
                continue
            self.assertFalse(row["facets"]["primary_eligible"])
            self.assertEqual(row["lifecycle"], "candidate")
            card = row["details"]["design"]
            check_card(row, card, LABELS)
            if prior:
                guides += 1
                fields += len(card["review"])
                self.assertNotIn("design", prior["details"])
                for key in ("files", "metadata_sha256", "entry_sha256", "provenance"):
                    self.assertEqual(prior[key], row[key])
            else:
                added += 1
                self.assertEqual(row["provenance"]["source"], "Local 04 editorial")
        self.assertEqual((guides, fields, added), (24, 142, 20))
        self.assertEqual(current["decisions"], previous["decisions"])

    def test_offline_open_and_old_snapshot(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "kb"
            export_readonly(ROOT, dest)
            self.assertFalse((dest / "mechanics").exists())
            for ref in ["rpg@0.1.0", "experimental@0.2.0"]:
                r = cli("open", ref, root=dest, script=dest / "tool/local_kb.py")
                self.assertIn("design", parse(r.stdout)["entry"]["details"])
            r = cli("query", "--kind", "type-guide", "--text", "\u4f53\u80b2",
                    root=dest, script=dest / "tool/local_kb.py")
            self.assertEqual(parse(r.stdout)["candidates"][0]["id"], "sports")
        old = cli("open", "rpg@0.1.0", "--snapshot", "kbs-37d24b2a17e12684", root=ROOT)
        self.assertNotIn("design", parse(old.stdout)["entry"]["details"])

    def test_wrong_card(self):
        row = next(x for x in load_catalog(ROOT)["entries"] if x["id"] == "rpg")
        for change in [{"entry_sha256": "0"*64}, {"review": []}, {"primary": ["invented"]}]:
            with self.assertRaises(ValueError):
                check_card(row, dict(row["details"]["design"], **change), LABELS)


class GraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.header, cls.rows, cls.profiles, cls.links, cls.graph = load_expanded(ROOT)

    def command(self, *args):
        r = cli(*args, "--package-version", "3.0.0", root=ROOT, script="mechanic_candidates.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = parse(r.stdout)
        self.assertFalse(result["h2_eligible"])
        return result

    def test_full_closure(self):
        self.assertEqual(len(self.profiles), 33)
        self.assertEqual(len(self.links), 100)
        self.assertEqual(len({(l["guide"], l["skeleton"]) for l in self.links}), 100)
        self.assertEqual(len({l["guide"] for l in self.links}), 44)
        self.assertEqual(len({l["skeleton"] for l in self.links}), 27)
        self.assertEqual(len(self.graph["definitions"]), 45)
        self.assertEqual(sum(map(len, self.graph["capabilities"].values())), 52)
        edges = {(ref, src) for ref, node in self.graph["definitions"].items()
                 for src in node["examples"]}
        self.assertEqual(len(edges), 136)
        self.assertEqual(len({src for _, src in edges}), 128)
        self.assertEqual(len(LABELS), 11)
        self.assertEqual(self.command("open", "preset.card_focus@0.1.0")["role"], "preset")
        for ref, profile in self.profiles.items():
            validate_profile(profile, expanded=True)
            self.assertEqual(len(profile), 8)
            self.assertEqual(profile["integration"]["order"][-1], "enable_input")
            if self.rows[ref]["kind"] == "mechanic-skeleton":
                self.assertTrue(self.graph["capabilities"][ref])

    def test_references_both_directions(self):
        for link in self.links:
            for field in ("skeleton", "guide"):
                r = trace(link[field], self.rows, self.links, self.graph)
                self.assertIn(link, [x.get("evidence") for x in r["edges"]])
        for ref in ("gear.reload@0.1.0", "recipe.timer_score_display@0.1.0", "ui.score_display@0.1.0"):
            self.assertTrue(self.command("trace", ref)["edges"])
        ranged = self.command("open", "skeleton.ranged@0.3.0")
        self.assertIn("gear.reload@0.1.0", ranged["capabilities"])
        self.assertNotIn("combat.shot@0.1.0", ranged["capabilities"])
        self.assertFalse(ranged["implementation_examples"])

    def test_filters_and_role(self):
        for name, value, expected in [
            ("perspective", "isometric", "tactics"), ("topology", "graph", "quest"),
            ("scheduler", "initiative", "turn_combat"), ("resolution", "raycast", "ranged"),
            ("projection", "perspective", "ranged"), ("context", "command", "orders"),
            ("save-scope", "run", "run_build")]:
            found = self.command("filter", "--"+name, value)["matches"]
            self.assertIn("skeleton."+expected+"@0.3.0", [x["ref"] for x in found])
        self.assertFalse(self.command("filter", "--clock", "turn", "--resolution", "raycast")["matches"])
        self.assertEqual(self.command("open", "skeleton.growth@0.3.0")["role"], "support")
        preset = self.command("open", "preset.tactical_zoom@0.3.0")
        self.assertEqual(preset["dependencies"], ["skeleton.tactics@0.3.0"])
        self.assertEqual(preset["profile"]["camera"]["zoom"], 1.5)
        self.assertEqual(self.profiles["skeleton.tactics@0.3.0"]["camera"]["zoom"], 1)

    def test_invalid_cross_dimension(self):
        for axis, key, wrong in [
            ("space", "dimension", "2D"), ("time", "scheduler", "round"),
            ("input", "context", "route"), ("motion_physics", "resolution", "path"),
            ("camera", "orientation", "orbit"), ("integration", "save_scope", "foreign"),
            ("loop", "decision", ""), ("resources_rules", "resource", "missing")]:
            profile = deepcopy(self.profiles["skeleton.ranged@0.3.0"])
            profile[axis][key] = wrong
            with self.subTest(axis=axis), self.assertRaises(ValueError):
                validate_profile(profile, expanded=True)

    def test_invalid_association_and_stale_sources(self):
        link = self.links[-1]
        for change in [{"anchor": "wrong"}, {"skeleton": "unknown"}, {"condition": ""}]:
            with self.assertRaises(ValueError):
                check_links(self.rows, self.profiles, [dict(link, **change)])
        with TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "mechanics/v3"
            shutil.copytree(ROOT / "mechanics/v3", folder)
            for name in ("associations.json", "skeletons.json", "connections.json", "manifest.json"):
                f = folder / name
                raw = f.read_bytes()
                f.write_bytes(raw + b" ")
                with self.assertRaisesRegex(ValueError, "drift"):
                    load_expanded(root)
                f.write_bytes(raw)

    def test_wrong_version(self):
        for args in [("open", "skeleton.tactics@0.3.0", "--package-version", "2.0.0"),
                     ("trace", "rpg@0.2.0"), ("open", "skeleton.third_person@0.1.0")]:
            r = cli(*args, root=ROOT, script="mechanic_candidates.py")
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse(r.stdout)


if __name__ == "__main__":
    unittest.main()
