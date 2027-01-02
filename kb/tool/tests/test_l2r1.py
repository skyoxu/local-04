"""L2 revision, immutable releases and source boundaries. ADR-0040/0042/0045/0066."""

from collections import Counter
import unittest

from kb.capabilities.l2r1 import build, catalog


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.graph, cls.routes = catalog.load("v2.14", "author")

    def test_versions_and_provenance(self):
        for mode in build.MODES:
            for version in build.VERSIONS:
                with self.subTest(version=version, mode=mode):
                    _, group, revision, manifest = catalog.resolve(version, mode)
                    self.assertEqual(group, "bilingual" if version == "v2.14" else "classic")
                    self.assertEqual(revision, version + "+l2.r5." + manifest["sha256"][:16])
                    view, _ = build.base(version, mode)
                    _, graph, routes = catalog.load(version, mode)
                    self.assertEqual(graph["documents"], view["documents"])
                    self.assertEqual(graph["filter_sha256"], view["filter_sha256"])
                    self.assertEqual(graph["statistics"], manifest["counts"])
                    for ref, node in view["nodes"].items():
                        if ref.startswith(("task.", "play.", "variant.")):
                            self.assertNotIn(ref, graph["nodes"])
                            self.assertTrue(routes[ref])
                        else:
                            self.assertEqual(node, graph["nodes"][ref])

    def test_reproducible_graph_and_evidence(self):
        for mode in build.MODES:
            modern, _ = build.base("v2.14", mode)
            for version in ["v2.8", "v2.14"]:
                with self.subTest(version=version, mode=mode):
                    view, _ = build.base(version, mode)
                    packed, routes = build.compile_view(view, build.bilingual(modern), mode)
                    _, actual, migration = catalog.load(version, mode)
                    self.assertEqual(packed, actual)
                    self.assertEqual(routes, migration)

    def test_shape_and_translations(self):
        for mode, definitions, extra in (("author", 631, 402), ("evaluation", 542, 176)):
            _, graph, routes = catalog.load("v2.14", mode)
            nodes = graph["nodes"]
            mappings = catalog.assignments(graph)
            self.assertEqual(len(mappings), 9969 + extra)
            self.assertEqual(Counter(nodes[k]["quality"] for k in mappings),
                             {"curated": 1516 + extra, "template": 8453})
            defined = {k for k in nodes if k.startswith("definition.")}
            self.assertEqual(len(defined), definitions)
            self.assertEqual(defined | mappings.keys(), {k for k, v in nodes.items() if v["level"] == "L2"})
            self.assertLessEqual(set(mappings.values()), defined)
            self.assertLessEqual({k for k in defined if k.startswith("definition.m:")}, set(mappings.values()))
            added = {k for k in mappings if k.startswith(("map.glb/", "map.a2z/"))}
            self.assertEqual(added | defined, {k for k in graph["zh"] if nodes[k]["level"] == "L2"})
            self.assertCountEqual(added, [k for owner, refs in routes.items()
                                          if not owner.startswith(("variant.", "map.")) for k in refs])
            for k, zh in graph["zh"].items():
                for field in ("title", "summary"):
                    self.assertTrue(nodes[k][field].strip())
                    self.assertTrue(zh[field].strip())
            for k in added:
                self.assertEqual(nodes[k]["title"], nodes[mappings[k]]["title"])
                self.assertEqual(graph["zh"][k]["title"], graph["zh"][mappings[k]]["title"])
                self.assertTrue(nodes[k]["candidate_only"])
                self.assertEqual(nodes[k]["quality"], "curated")

    def test_evaluation_exclusion(self):
        _, graph, routes = catalog.load("v2.14", "evaluation")
        self.assertNotIn("a2z", graph["sources"])
        self.assertFalse(any(doc["source"] == "a2z" for doc in graph["documents"].values()))
        self.assertFalse(any(k.startswith(("play.", "passage.a:")) for k in routes))
        self.assertFalse(any(k.startswith("map.a2z/") for k in graph["nodes"]))
        self.assertFalse(any(k.startswith("definition.m:undo_move@") for k in graph["nodes"]))

    def test_bilingual_and_negative_examples(self):
        query = catalog.search
        en = query(self.graph, "double jump", scope="afterglow")
        self.assertEqual(len(en), 1)
        self.assertEqual(en, query(self.graph, "\u4e8c\u6bb5\u8df3", scope="afterglow"))
        self.assertEqual(en[0]["maps"][0]["definition"], en[0]["ref"])
        for scope in ("chromashade", "ssitgim", "todays_best_spot", "rainwright"):
            self.assertEqual(query(self.graph, "double jump", scope=scope), [])
        self.assertEqual(query(self.graph, "wall jump", scope="chromashade"), [])
        self.assertEqual(query(self.graph, "wall jump", scope="ssitgim"), [])

    def test_all_titles_resolve_to_the_same_identity(self):
        for mode in build.MODES:
            for version in ("v2.8", "v2.14"):
                _, graph, _ = catalog.load(version, mode)
                index = catalog.Index(graph)
                for ref in index.titles:
                    for title in (graph["nodes"][ref]["title"], graph["zh"][ref]["title"]):
                        hit, = index.search(title, limit=1)
                        self.assertEqual(hit["ref"], ref, title)

    def test_quality_fallback(self):
        query = catalog.search
        title = "Boss-Gated Progression"
        selected = query(self.graph, title)[0]["maps"]
        self.assertEqual({m["quality"] for m in selected}, {"curated"})
        fallback = query(self.graph, title, scope="007-agent-under-fire")[0]["maps"]
        self.assertEqual([m["quality"] for m in fallback], ["template"])
        self.assertEqual(query(self.graph, "shield")[0]["level"], "L2")

    def test_migration_and_alternatives(self):
        origins = Counter(k.split(".")[0] for k in self.routes)
        self.assertEqual(origins, {"play": 104, "task": 72, "variant": 2, "passage": 23, "map": 1})
        alternatives = {e["to"] for e in self.graph["edges"] if e.get("alternative")}
        self.assertEqual(alternatives, {"claim.inventory.reject@0.2.0", "claim.inventory.destroy@0.2.0"})
        self.assertEqual(alternatives, {v for k, refs in self.routes.items()
                                       if k.startswith("variant.") for v in refs})
        old = next(k for k in self.routes if k.startswith("task.atom_attack_cooldown@"))
        targets = catalog.assignments(self.graph)
        self.assertEqual({targets[k].partition("@")[0] for k in self.routes[old]},
                         {"definition.c:bank_debit", "definition.o:cooldown_time"})

    def test_reject_invalid_inputs(self):
        with self.assertRaises(ValueError):
            catalog.resolve("v2.25", "author")
        with self.assertRaises(ValueError):
            catalog.resolve("v2.10", "other")
        with self.assertRaises(ValueError):
            catalog.checked_json(b"{}", "0" * 64)
        with self.assertRaises(ValueError):
            catalog.search(self.graph, "  ")


if __name__ == "__main__":
    unittest.main()
