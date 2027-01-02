"""Source and query regressions for ADR-0040, ADR-0042 and ADR-0067."""
import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

from kb.capabilities.l2r1 import build, catalog


class Repairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.graph, cls.routes = catalog.load("v2.14", "author")
        cls.index = catalog.Index(cls.graph)
        cls.nodes = cls.graph["nodes"]

    def test_missing_components(self):
        for scope, keys in {
            "combo_boss": ["hit_stun", "pathing"],
            "atom_dodge_hold": ["cooldown_time"],
            "combo_platform_guard": ["patrol"],
            "repo_watch_rotation": ["chase"],
            "repo_openrpg_status_engine": ["strengthen"],
        }.items():
            for key in keys:
                ref = next(k for k in self.index.titles if ":" + key + "@" in k)
                for name in (self.nodes[ref]["title"], self.graph["zh"][ref]["title"]):
                    self.assertEqual(self.index.search(name, scope=scope)[0]["ref"], ref)

    def test_scope_binding(self):
        for scope, term, required in [
            ("combo_lane_deny", "Passing lane interception", "combat.deflect"),
            ("bin_bit", "Category response", "input.sort_side"),
            ("bin_bit", "Category response", "input.expiry"),
        ]:
            result = self.index.search(term, scope=scope)[0]
            self.assertIn(required + "@0.1.0", result["maps"][0]["capabilities"])
        row = self.index.search("Category response", scope="odd_even_flash")[0]
        self.assertNotIn("input.expiry@0.1.0", row["maps"][0]["capabilities"])

    def test_evidence(self):
        for prefix, line in [("definition.m:death_ack", 34),
                             ("map.glb/combo_platform_guard/chase", 38),
                             ("map.glb/repo_wwii_battle_doctrine/overwatch", 55)]:
            node = next(r for r in self.nodes.values() if r["id"] == prefix)
            a, b = map(int, node["pointer"].replace("L", "").split("-"))
            self.assertTrue(a <= line <= b)

    def test_dot_is_not_any_debuff(self):
        row = self.index.search("Damage over time", scope="repo_openrpg_status_engine")[0]["maps"][0]
        self.assertIn("dot", row["summary"])
        self.assertIn("dot", row["zh"]["summary"])

    def test_provenance(self):
        for ref in self.index.targets:
            if ref.startswith(("map.a2z/", "map.glb/")):
                item = catalog.describe(self.graph, ref, self.index.targets, self.index.links)
                self.assertTrue(item["candidate_only"])
                self.assertEqual(item["curation"], "local04")

    def test_pages(self):
        checked = 0
        for ref, refs in self.index.instances.items():
            curated = sorted(k for k in refs if self.nodes[k]["quality"] == "curated")
            if len(curated) <= 50:
                continue
            observed = []
            offset = 0
            while offset is not None:
                row = self.index.search(self.nodes[ref]["title"], limit=50, map_offset=offset)[0]
                observed.extend(m["ref"] for m in row["maps"])
                offset = row["next_map_offset"]
                self.assertLessEqual(len(observed), len(curated))
            self.assertEqual(observed, curated)
            checked += 1
        self.assertGreaterEqual(checked, 9)

    def test_publication(self):
        original = build.base

        def late_failure(version, mode):
            if version == "v2.6" and mode == "author":
                raise ValueError("Injected late failure")
            return original(version, mode)

        with TemporaryDirectory() as tmp:
            dest, pins = Path(tmp) / "catalog", Path(tmp) / "pins.json"
            dest.mkdir()
            (dest / "author").mkdir()
            previous = dest / "author" / "classic.json.gz"
            previous.write_bytes(b"previous")
            pins.write_bytes(b"stable")
            with patch.object(build, "base", side_effect=late_failure):
                with self.assertRaisesRegex(ValueError, "Injected late failure"):
                    build.publish(dest, pins)
            self.assertEqual(previous.read_bytes(), b"previous")
            self.assertEqual(pins.read_bytes(), b"stable")
            self.assertEqual(list(dest.rglob("*.*")), [previous])

    def test_retained_paths(self):
        for mode in build.MODES:
            view, _ = build.base("v2.14", mode)
            _, graph, routes = catalog.load("v2.14", mode)
            index = catalog.Index(graph)
            linked = {e["from"] for e in view["edges"] if e["kind"] == "supports"
                      and e["from"].startswith(("task.", "play."))}
            self.assertEqual(len(linked), 73 if mode == "author" else 72)
            for owner in linked:
                self.assertTrue(any(index.links[r] or index.links[index.targets[r]]
                                    for r in routes[owner]), owner)
            for key in ("combat.deflect", "input.expiry", "input.sort_side"):
                if mode == "author" or key == "combat.deflect":
                    self.assertTrue(any(key + "@0.1.0" in index.links[k] for k in index.targets))

    def test_archive(self):
        for mode, count in (("author", 621), ("evaluation", 533)):
            revision, old, _ = catalog.load("v2.14", mode, "r1")
            self.assertIn("+l2.r1.", revision)
            self.assertEqual(old["statistics"]["definition"], count)
            _, graph, _ = catalog.load("v2.14", mode)
            for k in old["nodes"]:
                if k.endswith("@1.0.0"):
                    self.assertIn(k.split("@")[0] + "@1.1.0", graph["nodes"])
            key = "map.glb/combo_boss/threat_lock@1.0.0"
            for release in ("r2", "r3", "r4", "r5"):
                _, graph, routes = catalog.load("v2.14", mode, release)
                self.assertEqual(catalog.migrate("v2.14", mode, release, key, routes, graph),
                                 ["map.glb/combo_boss/threat_lock@1.1.0"])
