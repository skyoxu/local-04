"""M00 extension separation and immutable source tests (ADR-0035, ADR-0047)."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import TOOL, digest, read
else:
    from support import TOOL, digest, read

from verify_m00_extensions import DEFAULT, verify


class ExtensionTests(unittest.TestCase):
    def test_full_set_and_template_bindings(self):
        self.assertEqual(len(verify(DEFAULT)), 10)
        manifest = read(DEFAULT / "manifest.json")
        baseline = read(TOOL.parents[1] / "docs/workflows/local-02-m00.json")
        self.assertEqual(manifest["snapshot_id"], baseline["snapshot"]["snapshot_id"])
        self.assertEqual(manifest["catalog_sha256"], baseline["snapshot"]["sha256"])
        for source in baseline["entries"]:
            if "language" not in source:
                continue
            template = manifest["templates"][source["language"]]
            self.assertEqual(template["ref"], source["ref"])
            for key in ("entry", "original", "distribution"):
                self.assertEqual(template[key + "_sha256"], source[key]["sha256"])
            swap = template["checks"]["swap"]
            self.assertEqual(swap["counts"], [1, 1, 2, 2])
            self.assertEqual(swap["attached"], [True, False, True, False])
            self.assertEqual((swap["old_count"], swap["old_signals"]), (0, []))
            self.assertFalse(swap["final_bound"])
            self.assertEqual(swap["restored_count"], 1)

    def test_only_selected_files_required_and_bound(self):
        for selected, other in (("GDScript", "C#"), ("C#", "GDScript")):
            with self.subTest(selected=selected), TemporaryDirectory() as tmp:
                root = Path(tmp) / "partial"
                root.mkdir()
                shutil.copyfile(DEFAULT / "manifest.json", root / "manifest.json")
                files = verify(DEFAULT, selected)
                self.assertEqual(len(files), 5)
                for name in files:
                    target = root / name
                    target.parent.mkdir(exist_ok=True)
                    shutil.copyfile(DEFAULT / name, target)
                self.assertEqual(verify(root, selected), files)
                for language in (None, other):
                    with self.assertRaises((OSError, ValueError)):
                        verify(root, language)
                for name in files:
                    target = root / name
                    original = target.read_bytes()
                    target.write_bytes(original + b"x")
                    with self.assertRaisesRegex(ValueError, "digest mismatch"):
                        verify(root, selected)
                    target.write_bytes(original)
                with (root / "manifest.json").open("ab") as f:
                    f.write(b" ")
                with self.assertRaisesRegex(ValueError, "manifest digest"):
                    verify(root, selected)

    def test_original_supplement_unmodified(self):
        root = DEFAULT.with_name("engineering-extensions-1")
        self.assertEqual(digest((root / "manifest.json").read_bytes()),
                         "cb71945fce733f7e708249784350874ba3ff00252754d1d6607220aa47b85f3e")
        for item in read(root / "manifest.json")["files"]:
            self.assertEqual(digest((root / item["path"]).read_bytes()), item["sha256"])
