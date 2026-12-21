"""UAC-14a source identity and project isolation (ADR-0035, ADR-0036)."""
import hashlib
import json
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
ENTRY = ROOT / "kb/entries/engineering-template/local04.godot.windows-gdscript/0.1.1"
SOURCE = ENTRY / "src"
PIN = "01e3892fb4af8f63ef6461b35940d577fc4237ec06d2c39ed86864d7a8a34994"


class TemplateSourceTests(unittest.TestCase):
    def test_uac_14a_original_and_distribution_match_source(self):
        original = ENTRY / "original.zip"
        self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest(), PIN)
        entry = json.loads((ENTRY / "entry.json").read_text(encoding="utf-8"))
        self.assertEqual(entry["expected_archive_sha256"], PIN)
        files = {p.relative_to(SOURCE).as_posix(): p.read_bytes()
                 for p in SOURCE.rglob("*") if p.is_file() and
                 not {".godot", "artifacts", "__pycache__"}.intersection(p.relative_to(SOURCE).parts)}
        for archive in (original, ENTRY / entry["details"]["distribution"]):
            with self.subTest(archive=archive.name), ZipFile(archive) as package:
                excluded = {"template-manifest.json"}
                if archive == original:
                    excluded.add("artifacts/.gdignore")
                self.assertCountEqual(package.namelist(), files.keys() | excluded)
                for name, data in files.items():
                    self.assertEqual(package.read(name), data, name)

    def test_uac_14a_pure_gdscript_with_direct_mount(self):
        project = (SOURCE / "project.godot").read_text(encoding="utf-8")
        self.assertNotRegex(project, r"(?i)c#|\[dotnet\]|chapter|https?://|httpclient|httprequest")
        scene = (SOURCE / "scenes/main.tscn").read_text(encoding="utf-8")
        self.assertIn('[node name="GameMount" type="Node" parent="."]', scene.splitlines())

    def test_root_project_ignores_knowledge_tree(self):
        self.assertTrue((ROOT / "kb/.gdignore").is_file())
        self.assertTrue((ROOT / "artifacts/.gdignore").is_file())
        self.assertNotIn("res://kb/", (ROOT / "project.godot").read_text(encoding="utf-8"))
        presets = (ROOT / "export_presets.cfg").read_text(encoding="utf-8")
        filters = re.findall(r'^exclude_filter="([^"]*)"', presets, flags=re.MULTILINE)
        self.assertEqual(len(filters), len(re.findall(r"^\[preset\.\d+\]$", presets, re.MULTILINE)))
        self.assertTrue(filters)
        for excluded in filters:
            self.assertIn("res://kb/**", excluded.split(","))
            self.assertIn("res://artifacts/kb/**", excluded.split(","))
