"""Isolated evaluation build and monolingual field boundaries. ADR-0040/0045."""
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
import sys
import unittest

HERE = Path(__file__).resolve().parent
KB = HERE.parents[1]


def evaluation_only():
    import build214 as build
    pin = build.trusted("evaluation")
    with TemporaryDirectory() as raw:
        root = Path(raw) / "evaluation"
        actual = build.build(root, "evaluation")
        if actual != pin:
            raise AssertionError("evaluation receipt changed")
        _, view = build.verified(root, pin)
        build.check_data(view)
        if len(view["definitions_zh"]) != 491 or "a2z" in view["sources"]:
            raise AssertionError("wrong evaluation population")
        print(pin["snapshot_id"], pin["filter_sha256"])


def verify_history(source):
    """Check the externally retained historical evidence without rewriting it."""
    import json
    import re
    from build214 import RELEASES, check, digest, trusted, verified
    for mode in ("author", "evaluation"):
        pin = trusted(mode)
        _, view = verified(RELEASES / "v2.14" / mode, pin)
        previous = {row["previous"]: ref for ref, row in view["definitions_zh"].items()}
        for kind in ("review", "ledger"):
            raw = (source / mode / (kind + ".json")).read_bytes()
            check(digest(raw) == pin[kind + "_sha256"])
            refs = set(re.findall(r'"(definition\.[^"\s]+@\d+\.\d+\.\d+)"', raw.decode("utf-8")))
            check(refs and refs <= previous.keys())
            if kind == "review":
                reasons = json.loads(raw)["reasons"]
                check(refs == previous.keys() and all(reasons[old] for old in previous))
            print(mode, kind, len(refs), "mapped via previous")


class Boundaries(unittest.TestCase):
    def test_no_author_inputs(self):
        sources = {KB / "releases/manifest.json", HERE / "shared.psv", HERE / "ogm.psv",
                   HERE / "relations.json", HERE / "receipts.json", HERE.parent / "v213/receipts.json"}
        for version in ("v23", "v24", "v25", "v29", "v210", "v211", "v212", "v213", "v214"):
            sources.update((HERE.parent / version).glob("*.py"))
        sources.update(KB / "releases/v2.13/evaluation" / name for name in ("receipt.json", "bundle.zip"))
        with TemporaryDirectory() as raw:
            folder = Path(raw)
            for file in sources:
                dest = folder / file.relative_to(KB)
                dest.parent.mkdir(exist_ok=True, parents=True)
                copyfile(file, dest)
            child = folder / Path(__file__).resolve().relative_to(KB)
            command = [sys.executable, "-I", "-B", str(child), "--evaluation"]
            result = run(command, cwd=folder, capture_output=True, timeout=180)
            self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
            print(result.stdout.decode("utf-8").strip())

    def test_fields(self):
        from build214 import RELEASES, trusted, verified
        from evaluate214 import corpus
        _, view = verified(RELEASES / "v2.14/author", trusted("author"))
        key = "definition.g:ability-driven-backtracking"
        for lang, supported, neighbor in (("zh", "条件解锁", "能力限制探索范围"),
                                          ("en", "Conditional unlock", "Ability-Gated Exploration")):
            for field in ("titles", "summary", "core", "expanded"):
                texts = dict(zip(*corpus(view, lang, field), strict=True))
                self.assertEqual(supported in texts[key], field in ("core", "expanded"))
                self.assertNotIn(neighbor, texts[key])
                for ref, record in view["definitions_zh"].items():
                    node = view["nodes"][ref]
                    source = record if lang == "zh" else node
                    self.assertTrue(texts[node["id"]].startswith(source["title"].rstrip("。.")))
                    if field == "titles":
                        self.assertEqual(texts[node["id"]], source["title"])
                    else:
                        self.assertIn(source["summary"].rstrip("。."), texts[node["id"]])

    def test_glossary_conditions(self):
        from build214 import RELEASES, trusted, verified
        for mode in ("evaluation", "author"):
            _, view = verified(RELEASES / "v2.14" / mode, trusted(mode))
            rows = {k.partition("@")[0]: r for k, r in view["definitions_zh"].items()}
            self.assertIn("尝试进入同一格", rows["definition.c:cell_contest"]["summary"])
            self.assertIn("过山车轨道", rows["definition.g:track-design-sandbox"]["title"])
            self.assertIn("玩家界面与敌人感知系统共用", rows["definition.o:visibility_meter"]["summary"])
            links = [link for link in view["relations_zh"]
                     if "chip damage" in view["edges"][link["edge"]].get("basis", "")]
            self.assertTrue(any("格挡后仍受到的伤害" in link["description"] for link in links))

    def test_reachability(self):
        from evaluate214 import judge, score
        ids = ["def", "other"]
        nodes = {"d": dict(id="def"), "x": dict(id="other"), "a": dict(id="goal", level="L1")}
        view = dict(nodes=nodes, edges=[dict(kind="supports", **{"from": "d", "to": "a"})])
        cases = [("def", ["def"], True, 1), ("goal", ["other", "def"], True, 2),
                 ("goal", ["other"], True, 0), ("unknown", ["def"], False, 0)]
        selected = (cases * 4)[:14]
        labels = [dict(i=i, target=c[0], support=1) for i, c in enumerate(selected)]
        rows = [dict(i=i, part="natural", picks=c[1], visible=True) for i, c in enumerate(selected)]
        judge(view, ids, rows, labels)
        self.assertEqual([(r["available"], r["rank"]) for r in rows], [c[2:] for c in selected])
        totals = score(rows + [dict(part="control", picks=[], visible=False) for _ in range(24)])
        self.assertEqual(totals["reachable"], 11)
        self.assertEqual(totals["top"], [4, 8, 8])


if __name__ == "__main__":
    if sys.argv[1:] == ["--evaluation"]:
        sys.path.insert(0, str(HERE))
        evaluation_only()
    elif len(sys.argv) == 3 and sys.argv[1] == "--history":
        verify_history(Path(sys.argv[2]))
    else:
        unittest.main()
