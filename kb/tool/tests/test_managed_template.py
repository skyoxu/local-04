"""Local M00 delivery, ADR-0033/35/36/46. Never build managed code in the entry tree."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

if __package__:
    from .support import TOOL, cli, digest, parse, read
else:
    from support import TOOL, cli, digest, parse, read

from local_kb.admin_template import (CS_ORIGINAL, CS_REF, CS_RELEASE, CS_TEMPLATE, CS_VERSION,
                                     MANIFEST, archive_files, distribution, verify_csharp)

KB = TOOL.parent
BASE = Path("entries/engineering-template") / CS_TEMPLATE / CS_VERSION
ENTRY = read(KB / BASE / "entry.json")
DIST = ENTRY["details"]["distribution"]
CURRENT = "kbs-5b1d01428c2e4b35"
PRIOR = "kbs-07b076cddbbd05bd"


class ManagedTemplateTests(unittest.TestCase):
    def test_exact_open_and_snapshot_separation(self):
        result = cli("open", CS_REF, "--snapshot", CURRENT, root=KB)
        self.assertEqual(result.returncode, 0, result.stderr)
        opened = parse(result.stdout)
        self.assertEqual((opened["status"], opened["snapshot_id"], opened["catalog_version"]),
                         ("ok", CURRENT, "2026.12.8"))
        row = opened["entry"]
        self.assertEqual((row["ref"], row["lifecycle"], row["details"]["language"]), (CS_REF, "candidate", "C#"))
        self.assertEqual(row["files"][(BASE / DIST).as_posix()], CS_RELEASE)
        self.assertEqual(row["files"][(BASE / "original.zip").as_posix()], CS_ORIGINAL)
        missing = cli("open", CS_REF, "--snapshot", PRIOR, root=KB)
        self.assertEqual(parse(missing.stdout)["status"], "id_missing")
        self.assertNotEqual(missing.returncode, 0)
        old = cli("open", "local04.godot.windows-gdscript@0.1.1", "--snapshot", PRIOR, root=KB)
        self.assertEqual(parse(old.stdout)["status"], "ok")

    def test_managed_archive_has_exact_sources_and_no_generated_state(self):
        archive = verify_csharp(KB, ENTRY)
        files = archive_files(archive, CS_VERSION, template=CS_TEMPLATE, keep_manifest=True)
        self.assertEqual(set(parse(files.pop(MANIFEST))), {"id", "version", "files"})
        self.assertEqual(set(files), {
            "LocalGame.csproj", "LocalGame.sln", "README.md", "LICENSE.txt", "docs/architecture.md",
            "docs/ADR-001.md", "export_presets.cfg", "project.godot", "scenes/main.tscn",
            "scripts/Main.cs", "scripts/Main.cs.uid", "qa/Smoke.cs", "qa/Smoke.cs.uid"})
        self.assertEqual(distribution(files, CS_VERSION, template=CS_TEMPLATE), archive)
        project = ElementTree.fromstring(files["LocalGame.csproj"])
        self.assertEqual(project.attrib["Sdk"], "Godot.NET.Sdk/4.5.1")
        self.assertEqual(project.findtext("PropertyGroup/TargetFramework"), "net8.0")
        self.assertIn(b'res://scripts/Main.cs', files["scenes/main.tscn"])
        self.assertIn(b'name="GameMount"', files["scenes/main.tscn"])
        self.assertIn(b'project/assembly_name="LocalGame"', files["project.godot"])
        self.assertNotEqual(CS_RELEASE, CS_ORIGINAL)
        with self.assertRaisesRegex(ValueError, "identity"):
            archive_files(archive, CS_VERSION)

    def test_reject_original_substitution_source_change_and_missing_source(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / BASE
            shutil.copytree(KB / BASE, folder)
            (folder / DIST).write_bytes((folder / "original.zip").read_bytes())
            with self.assertRaisesRegex(ValueError, "distribution"):
                verify_csharp(root, ENTRY)
            shutil.copyfile(KB / BASE / DIST, folder / DIST)
            code = folder / "src/scripts/Main.cs"
            code.write_bytes(code.read_bytes().replace(b"IsActionPressed", b"IsActionReleased"))
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                verify_csharp(root, ENTRY)
            code.rename(code.with_suffix(".missing"))
            with self.assertRaises(FileNotFoundError):
                verify_csharp(root, ENTRY)

    def test_no_silent_fallback_for_unknown_ref(self):
        result = cli("build-template", "--ref", CS_TEMPLATE + "@0.1.1",
                     root=KB, script="local_kb_admin.py")
        self.assertNotEqual(result.returncode, 0)
