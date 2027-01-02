"""R5 bilingual L1 and L3 coverage and frozen R4 identities. ADR-0066, ADR-0067, ADR-0068."""

from collections import Counter
import json
import re
import subprocess
import sys
import unittest

from kb.capabilities.l2r1 import build, catalog


class BilingualLevels(unittest.TestCase):
    def test_coverage_and_archives(self):
        for mode in build.MODES:
            for version in ("v2.8", "v2.14"):
                with self.subTest(mode=mode, version=version):
                    _, old, routes = catalog.load(version, mode, "r4")
                    tag, graph, current = catalog.load(version, mode)
                    self.assertIn("+l2.r5.", tag)
                    self.assertEqual(current, routes)
                    for key in ("nodes", "sources", "documents", "filter_sha256", "edges", "statistics"):
                        self.assertTrue(old[key] == graph[key], key)
                    self.assertTrue(all(graph["zh"][k] == v for k, v in old["zh"].items()))
                    before, after = catalog.Index(old), catalog.Index(graph)
                    self.assertTrue(before.labels == after.labels)
                    self.assertTrue(before.titles == after.titles)
                    self.assertTrue(before.targets == after.targets)
                    self.check_graph(graph, old, after)

    def check_graph(self, graph, old, index):
        refs = {k for k, n in graph["nodes"].items() if n["level"] in ("L1", "L3")}
        counts = Counter(graph["nodes"][k]["level"] for k in refs)
        author = graph["mode"] == "author"
        self.assertEqual(counts, {"L1": 246, "L3": 172} if author else {"L1": 242, "L3": 19})
        self.assertEqual(graph["zh"].keys(), old["zh"].keys() | refs)
        originals = {k for k in refs if not graph["nodes"][k]["summary"].isascii()}
        self.assertEqual(len(originals), 6 if author else 5)
        self.assertEqual(originals, graph["en"].keys())
        for ref in refs:
            node = graph["nodes"][ref]
            data = catalog.describe(graph, ref, index.targets, index.links)
            for field in ("title", "summary"):
                self.assertRegex(data[field], "[a-zA-Z]", ref)
                self.assertRegex(data["zh"][field], "[\u4e00-\u9fff]", ref)
                self.assertEqual(node[field], data["zh"][field]
                                 if ref in originals else data[field], ref)
            self.assertEqual(data["parents"], node["parents"])
            self.assertEqual(data["pointer"], node.get("pointer"))
            if node["level"] == "L3":
                for token in re.findall(r"\b(?:\d+(?:\.\d+)?|[A-Z]+[A-Z0-9._-]*[0-9A-Z]|[a-z]+_[a-z]+)\b",
                                        node["summary"]):
                    self.assertIn(token, data["zh"]["summary"], ref)

    def test_open_both_directions(self):
        for ref, word in [("timer.once@0.1.0", "Increment once"),
                          ("claim.bin_bit.display@0.2.0", "one decimal")]:
            argv = [sys.executable, "-B", "-X", "utf8", catalog.__file__, "--mode", "author",
                    "--version", "v2.14", "--open", ref]
            result = json.loads(subprocess.check_output(argv, encoding="utf-8"))["result"]
            self.assertIn(word, result["summary"])
            self.assertRegex(result["zh"]["summary"], "[\u4e00-\u9fff]")

    def test_stale_source_rejected(self):
        from kb.capabilities.l2r1 import localize
        _, old, _ = catalog.load("v2.14", "evaluation", "r4")
        old["nodes"]["timer.once@0.1.0"]["summary"] += " changed"
        with self.assertRaisesRegex(ValueError, "Source changed"):
            localize.extend(old, build.encode)
