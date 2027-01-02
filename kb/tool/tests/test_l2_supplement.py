"""Scoped R3 supplements and historical replay. ADR-0040, ADR-0066, ADR-0067."""
from collections import Counter
import unittest

from kb.capabilities.l2r1 import build, catalog


class SupplementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.graph, cls.routes = catalog.load("v2.14", "author")
        cls.index = catalog.Index(cls.graph)

    def test_scoped_jump(self):
        en = self.index.search("Ground jump", scope="afterglow")
        self.assertTrue(en)
        self.assertEqual(en, self.index.search("\u5730\u9762\u8d77\u8df3", scope="afterglow"))
        jump, = en[0]["maps"]
        self.assertEqual(jump["pointer"], "L64-L64")
        for text in (jump["summary"], jump["zh"]["summary"]):
            self.assertIn("CHIP-1", text)
            self.assertNotIn("CHIP-2", text)
        second = self.index.search("Double Jump", scope="afterglow")[0]["maps"][0]
        self.assertIn("Second Coil", second["summary"])
        self.assertNotEqual(jump["definition"], second["definition"])

    def test_modify_without_veto(self):
        scope = "repo_slayrobot_interceptor_chain"
        en = self.index.search("Status effect resolution", scope=scope)
        self.assertTrue(en)
        self.assertEqual(en, self.index.search("\u72b6\u6001\u6548\u679c\u7ed3\u7b97", scope=scope))
        modify, = en[0]["maps"]
        veto, = self.index.search("Status action veto", scope=scope)[0]["maps"]
        self.assertNotEqual(veto["definition"], modify["definition"])
        self.assertIn("working values", modify["summary"])
        self.assertIn("veto", veto["summary"])
        self.assertIn("combat.status@0.1.0", en[0]["capabilities"])

    def test_blink_not_ground_jump(self):
        self.assertFalse(self.index.search("Ground jump", scope="chroma_bastion"))
        old = "map.a2z/chroma_bastion/jump@1.1.0"
        self.assertNotIn(old, self.graph["nodes"])
        new, = catalog.migrate("v2.14", "author", "r3", old, self.routes, self.graph)
        self.assertEqual(new, "map.a2z/chroma_bastion/teleport_blink@1.2.0")
        self.assertIn("no path collision", self.graph["nodes"][new]["summary"])
        self.assertNotIn("motion.jump@0.1.0", self.index.links[new])
        self.assertNotIn(old, self.routes["play.chroma_bastion@0.2.0"])
        self.assertIn(new, self.routes["play.chroma_bastion@0.2.0"])

    def test_explicit_negatives(self):
        for scope in ("todays_best_spot", "combo_jump_x_platform_phase"):
            self.assertFalse(self.index.search("Double Jump", scope=scope))
        self.assertFalse(self.index.search("Walk", scope="atom_dodge_hold"))
        self.assertFalse(self.index.search("Wall Jump", scope="chromashade"))

    def test_replay_and_exact_delta(self):
        for mode in build.MODES:
            modern, _ = build.base("v2.14", mode)
            for version in ("v2.8", "v2.14"):
                with self.subTest(version=version, mode=mode):
                    base, _ = build.base(version, mode)
                    before, prior, routes = catalog.load(version, mode, "r2")
                    self.assertIn("+l2.r2.", before)
                    self.assertEqual((prior, routes), build.compile_view(
                        base, build.bilingual(modern), mode, revision="r2"))
                    current, graph, next_routes = catalog.load(version, mode, "r3")
                    self.assertIn("+l2.r3.", current)
                    self.check_delta(mode, prior, graph, routes, next_routes)

    def check_delta(self, mode, prior, graph, routes, next_routes):
        author = mode == "author"
        obsolete = "map.a2z/chroma_bastion/jump@1.1.0"
        old, new = prior["nodes"], graph["nodes"]
        self.assertEqual(old.keys() - new.keys(), {obsolete} if author else set())
        for k in old.keys() & new.keys():
            self.assertEqual(old[k], new[k])
            self.assertEqual(prior["zh"].get(k), graph["zh"].get(k))
        for owner, refs in routes.items():
            self.assertLessEqual(set(refs) - {obsolete}, set(next_routes[owner]))
        self.assertEqual(prior["documents"], graph["documents"])
        self.assertEqual(prior["sources"], graph["sources"])
        self.assertEqual(prior["filter_sha256"], graph["filter_sha256"])
        kept = Counter(build.encode(e) for e in prior["edges"]
                       if obsolete not in (e["from"], e["to"]))
        self.assertFalse(kept - Counter(map(build.encode, graph["edges"])))
        index = catalog.Index(graph)
        added = new.keys() - old.keys()
        self.assertEqual(len(added), 55 if author else 21)
        self.assertEqual(len(index.targets), 10371 if author else 10145)
        self.assertEqual(len(catalog.assignments(prior)), 10317 if author else 10124)
        self.assertEqual(len({new[k]["scope"] for k in added}), 25 if author else 14)
        self.assertEqual("map.glb/repo_youtd2_attack_cycle/auto_fire@1.2.0" in added, author)
        for k in added:
            self.assertTrue(k.startswith(("map.glb/", "map.a2z/")) and k.endswith("@1.2.0"))
            self.assertIn(index.targets[k], old)
            self.assertEqual(new[k]["quality"], "curated")
            self.assertTrue(new[k]["candidate_only"])
            self.assertEqual(new[k]["curation"], "local04")
            for title in (new[k]["title"], graph["zh"][k]["title"]):
                row = index.search(title, scope=new[k]["scope"])[0]
                self.assertEqual(row["ref"], index.targets[k])
                self.assertEqual([m["ref"] for m in row["maps"]], [k])

    def test_pinned_source_cues(self):
        view, _ = build.base("v2.14", "author")
        docs = {}
        build.evidence(view, docs, "author")
        for suffix, cue in [
            ("afterglow/jump", "Kinetic Coil"),
            ("chroma_bastion/teleport_blink", "guard jump is teleport"),
            ("repo_slayrobot_interceptor_chain/status", "working values"),
            ("combo_tactics_turn/counter", "provokes no retaliation"),
            ("snowfall_draw/shield", "shields do not block lasers"),
            ("todays_best_spot/dash", "does not evade attack hitboxes"),
        ]:
            k, = (key for key in self.index.targets if key.endswith("/" + suffix + "@1.2.0"))
            node = self.graph["nodes"][k]
            self.assertIn(cue, build.passage(docs, node["parents"][0], node["pointer"]))
