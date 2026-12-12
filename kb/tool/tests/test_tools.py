"""Engine tool catalog and soft diagnostics, ADR-0033 and ADR-0034."""
from copy import deepcopy
import json
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from pathlib import Path

if __package__:
    from .support import TOOL, cli, read, run
else:
    from support import TOOL, cli, read, run

from local_kb.kinds.tool import validate
from local_kb.matching import score, tokens

ROOT = TOOL.parent
SCENE = "\u521b\u5efa\u573a\u666f"
EDIT = "\u7f16\u8f91\u8282\u70b9"
CAPTURE = "\u622a\u5c4f"
AGENT = "aigengame/godot-agent"
IVAN = "IvanMurzak/Godot-MCP"
AI = "hi-godot/godot-ai"
SOLO = "Coding-Solo/godot-mcp"
GUIDE = "haxqer/godot-skill"
ENV = ["--godot-version", "4.6", "--python-version", "3.13"]


class ToolTests(unittest.TestCase):
    def query(self, op, *args):
        flags = ["--filter", "operation=" + op] if op else []
        p = cli("query", "--kind", "tool", *flags, *args, root=ROOT)
        self.assertEqual((p.returncode, p.stderr), (0, b""))
        return {row["title"]: row for row in json.loads(p.stdout)["candidates"]}

    def test_uac_13_create_and_edit_without_desktop(self):
        for op in (SCENE, EDIT):
            row = self.query(op, *ENV, "--desktop", "false")[AGENT]
            self.assertEqual(row["compatibility"], "applicable")
            self.assertEqual(list(row["by_operation"]), [op])
            self.assertNotIn("desktop", row["requirements"])
        low = self.query(SCENE, "--godot-version", "4.5")[AGENT]
        self.assertEqual(low["compatibility"], "unmet_conditions")
        self.assertEqual(low["requirements"]["godot_version"], "4.6")
        self.assertEqual(low["unmet_conditions"], ["godot_version"])
        self.assertEqual(low["missing_conditions"], ["python_version"])
        missing = self.query(SCENE, "--godot-version", "4.6")[AGENT]
        self.assertEqual(missing["compatibility"], "needs_verification")
        self.assertEqual(missing["missing_conditions"], ["python_version"])
        self.assertEqual(self.query(SCENE, *ENV, "--language", "invalid")[AGENT]["unmet_conditions"],
                         ["language"])

    def test_uac_13_operation_normalization_and_filters(self):
        capture = self.query(None, "--text", CAPTURE + "\u3002", *ENV, "--desktop", "false")
        self.assertEqual(capture[AGENT]["unmet_conditions"], ["desktop"])
        uid = self.query(None, "--text", "uid \u64cd\u4f5c", "--godot-version", "4.3",
                         "--godot-bin", "true", "--node-version", "18", "--npm", "true")
        self.assertEqual(uid[SOLO]["unmet_conditions"], ["godot_version"])
        self.assertEqual(set(self.query(None, "--filter", "dotnet_editor=true")), {IVAN})
        self.assertEqual(set(self.query(None, "--filter", "plugin=true")), {AI})
        desktop = self.query(None, "--filter", "desktop=true")
        self.assertIn(CAPTURE, desktop[AGENT]["by_operation"])
        self.assertNotIn(SCENE, desktop[AGENT]["by_operation"])
        self.assertFalse(self.query(SCENE, "--filter", "desktop=true"))
        self.assertIn(AGENT, self.query(SCENE, "--filter", "desktop=false"))

    def test_uac_13_interactive_desktop_operations(self):
        self.assertEqual(self.query(CAPTURE, *ENV)[AGENT]["missing_conditions"], ["desktop"])
        for op in [CAPTURE, "\u5f55\u5e27", "\u6293\u5c4f"]:
            row = self.query(None, "--text", op, *ENV, "--desktop", "false")[AGENT]
            self.assertEqual(row["unmet_conditions"], ["desktop"])
            self.assertEqual(row["by_operation"][SCENE]["compatibility"], "applicable")
            self.assertEqual(self.query(op, *ENV, "--desktop", "true")[AGENT]["compatibility"],
                             "applicable")

    def test_plugin_assembly_and_uid_constraints(self):
        rows = self.query(SCENE, "--godot-version", "4.7", "--uv", "true", "--plugin", "false",
                          "--dotnet-editor", "true", "--dotnet-sdk", "true", "--assembly", "false")
        self.assertEqual(rows[AI]["unmet_conditions"], ["plugin"])
        self.assertEqual(rows[IVAN]["unmet_conditions"], ["assembly"])
        self.assertEqual(self.query(SCENE, *ENV)[IVAN]["missing_conditions"],
                         ["assembly", "dotnet_editor", "dotnet_sdk"])
        flags = ["--godot-version", "4.3", "--godot-bin", "true", "--node-version", "18",
                 "--npm", "true"]
        self.assertEqual(self.query(SCENE, *flags)[SOLO]["compatibility"], "applicable")
        self.assertEqual(self.query("UID \u64cd\u4f5c", *flags)[SOLO]["unmet_conditions"],
                         ["godot_version"])

    def test_readiness_and_evidence_are_separate_from_compatibility(self):
        rows = self.query(None, "--installed-tool", AGENT, "--godot-version", "4.5")
        self.assertEqual(set(rows), {GUIDE, IVAN, AI, SOLO, AGENT})
        self.assertEqual(rows[AGENT]["readiness"], "installed")
        self.assertEqual(rows[AGENT]["compatibility"], "unmet_conditions")
        self.assertEqual(rows[AGENT]["evidence"], {"upstream": "upstream-claim",
                                                  "local_installation": "caller-reported",
                                                  "project_verification": None})
        self.assertEqual(rows[AI]["readiness"], "installable")
        self.assertIsNone(rows[AI]["evidence"]["local_installation"])
        self.assertEqual(rows[GUIDE]["readiness"], "readable")
        self.assertEqual(rows[GUIDE]["compatibility"], "reference_only")

    def test_no_installs_or_project_writes(self):
        args = ["query", "--kind", "tool", "--kb-root", str(ROOT)]
        with patch("subprocess.Popen") as child, patch("os.system") as shell:
            data, code = run(args)
            self.assertEqual((code, len(json.loads(data)["candidates"])), (0, 5))
            child.assert_not_called()
            shell.assert_not_called()
        with TemporaryDirectory() as game:
            self.assertEqual(cli(*args, root=None, cwd=game).returncode, 0)
            self.assertFalse(list(Path(game).iterdir()))

    def test_sources_and_stars_do_not_affect_ranking(self):
        values = {SOLO: (6536, 6988), AI: (3417, 4020), AGENT: (57, 60),
                  IVAN: (326, 410), GUIDE: (254, 260)}
        for name, row in self.query(None).items():
            info = row["details"]
            self.assertEqual((info["stars_snapshot"], info["stars_observed"]), values[name])
            self.assertIn(row["provenance"]["revision"], info["license_url"])
            expected = score(row, SCENE, tokens(SCENE))
            info.update(stars_observed=0, stars_snapshot=999999)
            self.assertEqual(score(row, SCENE, tokens(SCENE)), expected)

    def test_reject_misleading_metadata(self):
        base = read(ROOT / "entries/tool/tool.aigengame.godot-agent/0.1.0/entry.json")
        for section, key, value in [
                ("provenance", "revision", "main"), ("details", "license_url", "https://example.org"),
                ("details", "stars_snapshot", True), ("details", "desktop_conditions", []),
                ("details", "evidence_level", "project-verified"), ("details", "supported_languages", []),
                ("details", "operation_requirements", {"foreign": {}}),
                ("details", "operation_requirements", {CAPTURE: {"desktop": "true"}}),
                ("details", "requirements", {"godot_version": "4.x"}), ("facets", "mode", [])]:
            row = deepcopy(base)
            row[section][key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                validate(row)
