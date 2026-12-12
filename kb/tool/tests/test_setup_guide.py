"""Read-only setup and accepted GDD examples under ADR-0033 and ADR-0035."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import TOOL, cli, digest, parse, read, write
else:
    from support import TOOL, cli, digest, parse, read, write


class SetupGuideTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name) / "design"
        self.game = Path(temp.name) / "game"
        self.game.mkdir()
        (self.game / "project.godot").write_text("config_version=5\n", encoding="utf-8")

    def tree(self):
        return {p.relative_to(self.game): (p.stat().st_mtime_ns, digest(p.read_bytes()) if p.is_file() else None)
                for p in self.game.rglob("*")}

    def open_guide(self):
        before = self.tree()
        result = cli("open", "local04.setup_guide@0.1.0", root=None, cwd=self.game)
        self.assertEqual(result.returncode, 0, result.stdout)
        data = parse(result.stdout)
        self.assertEqual(data["status"], "ok")
        entry = data["entry"]
        self.assertEqual(entry["provenance"]["revision"], "47c8e1f02a3fd68af97fe2d218c066e7bcb79d11")
        directory = TOOL.parent / entry["path"]
        body = directory / "body.md"
        self.assertEqual(entry["files"], {entry["path"] + "/body.md": digest(body.read_bytes())})
        info = read(directory / "entry.json")
        self.assertEqual(info["maturity"], "guidance")
        self.assertIs(info["details"]["writes_project"], False)
        self.assertEqual(self.tree(), before)
        return info["details"], body.read_text(encoding="utf-8")

    def test_uac_02_order_and_read_only_reopen(self):
        details, body = self.open_guide()
        self.assertEqual(self.open_guide(), (details, body))
        self.assertEqual(details["metadata"], "\u5f85\u91cd\u6784")
        order = ["\u672a\u9009\u62e9\u65f6\u91c7\u7528 `playable-ea`", "\u6e05\u7406\u65e7\u540d\u79f0\u4e0e\u8def\u5f84", "\u4fee\u590d\u9605\u8bfb\u5165\u53e3",
                 "\u9879\u76ee\u5143\u6570\u636e\u5f85\u91cd\u6784", "\u8fd0\u884c\u76ee\u6807\u4ed3\u786c\u68c0\u67e5", "\u6309\u9700\u6253\u5f00\u5065\u5eb7\u9875"]
        positions = [body.index(step) for step in order]
        self.assertEqual(positions, sorted(positions))
        for name in ("README.md", "AGENTS.md", "docs/PROJECT_DOCUMENTATION_INDEX.md",
                     "docs/agents/00-index.md", ".github/", "project.godot"):
            self.assertIn(name, body[:positions[4]])

    def test_uac_03_only_accepted_project_readable_offline(self):
        details, body = self.open_guide()
        self.assertEqual(details["gdd_root"], "docs/gdd/")
        self.assertIn("\u53ea\u6307\u5411\u672c\u4ed3 `docs/gdd/`", body)
        self.assertIn("\u4e0d\u4f7f\u7528\u786c\u94fe\u63a5\u3001\u8f6f\u94fe\u63a5\u6216\u5de5\u4f5c\u533a\u5b9e\u65f6\u6620\u5c04", body)
        # Exercise the documented example as a consumer. The query never installs a GDD.
        rows = [line.split("|")[2].strip() for line in body.splitlines() if line.startswith("| ")]
        fields = details["index_fields"]
        self.assertEqual(fields, ["source_project", "revision", "h1_ref", "local_path"])
        record = dict(zip(fields, rows[1:], strict=True))
        record["h1_ref"] = record["h1_ref"].split("\uff08")[0]
        record["local_path"] = record["local_path"].strip("`")
        self.assertEqual(record, dict(source_project="\u96fe\u6e2f", revision="r12",
                                      h1_ref="h1-fogharbor-r12", local_path="docs/gdd/GDD.md"))
        for project in ("\u96fe\u6e2f", "\u949f\u697c"):
            path = self.workspace / project / "GDD.md"
            path.parent.mkdir(parents=True)
            path.write_text(project + " r12", encoding="utf-8")
        source = self.workspace / record["source_project"] / "GDD.md"
        local = self.game / record["local_path"]
        local.parent.mkdir(parents=True)
        local.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        index = self.game / "index.json"
        write(index, [record])
        self.assertFalse(local.samefile(source))
        local.write_text("local edit", encoding="utf-8")
        self.assertEqual(source.read_text(encoding="utf-8"), "\u96fe\u6e2f r12")
        local.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        source.write_text("\u96fe\u6e2f r13", encoding="utf-8")
        self.workspace.rename(self.workspace.with_name("offline"))
        self.open_guide()
        self.assertEqual(read(index), [record])
        accepted = self.game / read(index)[0]["local_path"]
        self.assertEqual(list(self.game.rglob("GDD.md")), [accepted])
        self.assertEqual(accepted.read_text(encoding="utf-8"), "\u96fe\u6e2f r12")
