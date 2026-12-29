"""Same-ID Chinese data and evidence isolation. ADR-0040 and ADR-0045."""
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
RELEASES = ROOT / "releases"


def read_bundle(version, mode):
    with ZipFile(RELEASES / version / mode / "bundle.zip") as bundle:
        return json.loads(bundle.read("view.json")), json.loads(bundle.read("counterexamples.json"))


def definitions(view):
    return {n["id"]: (k, n) for k, n in view["nodes"].items() if k.startswith("definition.")}


class ChineseDefinitions(unittest.TestCase):
    def test_complete(self):
        for mode, count, empty in (("author", 515, 76), ("evaluation", 491, 69)):
            self.assertIn("v2.14/" + mode, json.loads((RELEASES / "manifest.json").read_bytes()).keys())
            old, before = read_bundle("v2.13", mode)
            view, after = read_bundle("v2.14", mode)
            zh = view["definitions_zh"]
            prior, current = definitions(old), definitions(view)
            self.assertEqual(count, len(zh))
            self.assertEqual(set(zh), {ref for ref, _ in current.values()})
            self.assertEqual(prior.keys(), current.keys())
            self.assertEqual(sum(not row["links"] for row in zh.values()), empty)
            links = {k: set() for k, _ in prior.values()}
            for edge in old["edges"]:
                if edge["from"] in links and edge["kind"] == "supports":
                    links[edge["from"]].add(edge["to"])
            for key, (ref, node) in current.items():
                old_ref, n = prior[key]
                row = zh[ref]
                self.assertNotEqual(old_ref, ref)
                self.assertEqual(node["version"], "0.1.2" if n["version"] == "0.1.1" else "0.1.1")
                self.assertEqual(row["definition_sha256"], node["sha256"])
                self.assertEqual(row["previous"], old_ref)
                self.assertTrue(row["aliases"])
                for field in (row["title"], row["summary"], row["mechanism"], *row["aliases"]):
                    self.assertRegex(field, r"[\u3400-\u9fff]")
                    self.assertNotRegex(field, r"[A-Za-z]")
                self.assertEqual(n["translations"], node["translations"])
                self.assertTrue(set(n["translations"]) <= {row["title"], *row["aliases"]})
                self.assertEqual({k: node[k] for k in n if k not in ("version", "sha256", "translations")},
                                 {k: n[k] for k in n if k not in ("version", "sha256", "translations")})
                self.assertEqual(set(row["links"]), links[old_ref])
                for target, name in row["links"].items():
                    self.assertEqual(name, old["nodes"][target]["entry"]["details"]["suggested_term"])
            for field in ("snapshot_id", "filter_sha256", "catalog_version", "mode"):
                self.assertEqual(after[field], view[field])
            self.assertEqual(len(before["counterexamples"]), len(after["counterexamples"]))
            for ref, data in before["counterexamples"].items():
                name = ref.partition("@")[0]
                new_ref, node = current[name] if name in current else (ref, view["nodes"][ref])
                self.assertEqual(after["counterexamples"][new_ref], dict(data, definition_sha256=node["sha256"]))

    def test_modes(self):
        author, _ = read_bundle("v2.14", "author")
        evaluation, _ = read_bundle("v2.14", "evaluation")
        isolated = evaluation["definitions_zh"]
        self.assertEqual(len(set(author["definitions_zh"]) - set(isolated)), 24)
        self.assertNotIn("a2z", evaluation["sources"])
        for ref, row in isolated.items():
            expected = dict(author["definitions_zh"][ref])
            if ref == "definition.o:timed_challenge@0.1.1":
                self.assertEqual(set(expected["links"]), {"input.timed_sort@0.1.0", "time.deadline@0.1.0"})
                self.assertNotIn("input.timed_sort@0.1.0", evaluation["nodes"])
                expected["links"] = {"time.deadline@0.1.0": "限时挑战"}
            self.assertEqual(row, expected)
        self.assertEqual(author["definitions_zh"]["definition.o:air_dash@0.1.1"]["title"], "空中冲刺")

    def test_directed_relations(self):
        from collections import Counter
        for mode in ("author", "evaluation"):
            old, _ = read_bundle("v2.13", mode)
            new, _ = read_bundle("v2.14", mode)
            previous = definitions(old)
            catalog = new["definitions_zh"]
            refs = {previous[key][0]: ref for key, (ref, _) in definitions(new).items()}
            def replace(item):
                return {k: refs.get(v, v) if isinstance(v, str) else v for k, v in item.items()}
            for group in ("edges", "decisions"):
                self.assertEqual([replace(r) for r in old[group]], new[group])
            incoming = {k: [] for k in catalog}
            outgoing = {k: [] for k in catalog}
            expected = [(i, edge) for i, edge in enumerate(new["edges"])
                        if edge["from"] in catalog and edge["to"] in catalog]
            self.assertEqual(len(expected), 2015)
            self.assertEqual(Counter(e["kind"] for _, e in expected),
                             dict(synergies=1185, prerequisites=556, conflicts=28, related=244, uses_definition=2))
            for i, ((index, edge), item) in enumerate(zip(expected, new["relations_zh"], strict=True)):
                a, b = edge["from"], edge["to"]
                self.assertEqual(item["edge"], index)
                incoming[b].append(i)
                outgoing[a].append(i)
                for key in (a, b):
                    self.assertIn(catalog[key]["title"], item["description"])
            for key, row in catalog.items():
                self.assertEqual(row["outgoing"], outgoing[key])
                self.assertEqual(row["incoming"], incoming[key])
            self.assertTrue(any(incoming[k] and not outgoing[k] for k in catalog))
            self.assertTrue(any(not (incoming[k] or outgoing[k]) for k in catalog))

    def test_reader(self):
        from .test_capability_v211 import NaturalTests
        for mode in ("evaluation", "author"):
            class Probe(NaturalTests):
                release = "v2.14/" + mode
            Probe.setUpClass()
            try:
                texts = ("玩家获得护盾。\n它吸收0点伤害。", "角色1奔跑消耗体力。\n角色2休息后恢复体力。",
                         "玩家获得护盾。\n它吸收20点伤害。")
                zero, mixed, valid = Probe().query(texts)
                def strong(hits):
                    return [r["node"]["id"] for r in hits if r["comparison"]["strength"] == "strong"]
                self.assertNotIn("definition.o:shield", strong(zero))
                self.assertNotIn("definition.o:stamina", strong(mixed))
                self.assertIn("definition.o:shield", strong(valid))
            finally:
                Probe.doClassCleanups()

    def test_terms(self):
        for mode in ("evaluation", "author"):
            view, _ = read_bundle("v2.14", mode)
            terms = view["definition_terms_zh"]
            def text(node):
                ref, = [k for k in view["definitions_zh"] if k.partition("@")[0] == node]
                return view["definitions_zh"][ref]["summary"]
            self.assertRegex(text("definition.g:boss-weakness-network"), "每个首领.*只有.*才能高效")
            self.assertIn("抵达失败线前", text("definition.g:fixed-formation-shooter"))
            self.assertIn("直接侦测", text("definition.o:last_known_position_search"))
            self.assertEqual(terms["快速奔跑"], ["definition.o:sprint@0.1.1"])
            self.assertEqual(terms["空中突进"], ["definition.o:air_dash@0.1.1"])
            self.assertEqual(terms["空中冲刺"], ["definition.o:air_dash@0.1.1"])
            expected = {}
            for ref, row in view["definitions_zh"].items():
                for word in [row["title"], *row["aliases"]]:
                    expected.setdefault(word, []).append(ref)
            self.assertEqual(expected, terms)
            self.assertEqual("全盘相同方块合并" in terms, mode == "author")

    def test_advisory(self):
        for mode in ("evaluation", "author"):
            view, _ = read_bundle("v2.14", mode)
            messages = {x["edge"]: x["description"] for x in view["relations_zh"]}
            advisory = [(i, e) for i, e in enumerate(view["edges"])
                        if e.get("basis", "").startswith("OGM ") and i in messages]
            self.assertEqual(len(advisory), 532)
            for i, e in advisory:
                self.assertIn("建议", messages[i])
                self.assertNotIn("列为前置机制", messages[i])
            for source, clue in (("Jump arcs depend", "重力比例"), ("Flee decisions", "或生存压力"),
                                 ("Ladder climb needs prompts", "攀附点可用且出口受阻"),
                                 ("Color matching puzzles need non-color", "非颜色线索"),
                                 ("Vehicle damage needs repair", "若载具损伤可修复")):
                line, = [messages[i] for i, e in advisory if source in e["basis"]]
                self.assertIn(clue, line)
            for kind, prefix in (("prerequisites", "前置机制"), ("synergies", "配合使用")):
                rows = [messages[i] for i, e in enumerate(view["edges"])
                        if e["from"].startswith("definition.g:ability-driven-backtracking@") and
                        e["to"].startswith("definition.g:ability-gated-exploration@") and e["kind"] == kind]
                self.assertEqual(len(rows), 1)
                self.assertIn(prefix, rows[0])

    def test_algorithm_preserved(self):
        for mode in ("author", "evaluation"):
            with ZipFile(RELEASES / "v2.13" / mode / "bundle.zip") as orig, \
                    ZipFile(RELEASES / "v2.14" / mode / "bundle.zip") as new:
                self.assertEqual(orig.namelist(), new.namelist())
                for filename in orig.namelist():
                    if filename not in ("view.json", "counterexamples.json"):
                        content = orig.read(filename)
                        if filename == "reader25.py":
                            content = content.replace(b"2026.12.7", b"2026.12.8")
                        self.assertTrue(content == new.read(filename), filename)
