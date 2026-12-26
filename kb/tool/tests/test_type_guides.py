"""Fixed design references and offline queries, ADR-0033 and ADR-0034."""
from importlib import import_module
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import TOOL, cli, digest, read, write
else:
    from support import TOOL, cli, digest, read, write

from local_kb.admin_snapshot import snapshot
from local_kb.kinds import module

ROOT = TOOL.parent
GUIDES = ROOT / "entries/type-guide"
PIN = "8cc609834f389f2356542fb8d83bf5f9368c6235"
GUIDE = import_module("local_kb.kinds.type-guide")


class TypeGuideTests(unittest.TestCase):
    def query(self, *args, root=ROOT, kind="type-guide"):
        result = cli("query", "--kind", kind, *args, root=root)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_all_guides_pinned_with_original_placeholders(self):
        paths = sorted(GUIDES.glob("*/0.1.0/entry.json"))
        self.assertEqual(len(paths), 24)
        originals = []
        for path in paths:
            entry = read(path)
            self.assertEqual(entry["provenance"], {
                "source": "skyoxu/godotgame", "revision": PIN,
                "path": f"docs/game-type-guides/{entry['id']}.md"})
            self.assertEqual(entry["kind"], "type-guide")
            self.assertIs(entry["facets"]["primary_eligible"], False)
            body = path.with_name("body.md").read_bytes()
            originals.append(body)
            self.assertEqual(entry["details"]["known_gaps"],
                             re.findall(r"{{[^{}]+}}", body.decode("utf-8")))
        # Source bodies sorted by CSV id, independently of the mutable guide directory.
        self.assertEqual(digest(b"".join(originals)),
                         "2c950c209bb8f6b0599fcb878b81024c28a31a6935db37e9ac5dedc6c153c8c8")

    def test_exact_match_and_zero_hit_with_all_guides(self):
        prior = ("--snapshot", "kbs-37d24b2a17e12684")
        value = self.query("--text", "action-platformer", *prior)
        self.assertEqual((value["status"], value["searched_count"]), ("hit", 24))
        item, = value["candidates"]
        self.assertEqual(item["ref"], "action-platformer@0.1.0")
        self.assertEqual(item["provenance"]["path"], "docs/game-type-guides/action-platformer.md")
        self.assertEqual(item["provenance"]["revision"], PIN)
        self.assertIn("{{movement_mechanics}}", item["details"]["known_gaps"])
        self.assertEqual(item["details"]["role"], "reference-only")
        miss = self.query("--text", "unlisted-fixture-type-0791", *prior)
        self.assertEqual((miss["status"], miss["candidates"], miss["searched_count"]),
                         ("zero_hit", [], 24))

    def test_expanded_current_guide_scope(self):
        for text, status in [("action-platformer", "hit"), ("unlisted-fixture-type-0791", "zero_hit")]:
            data = self.query("--text", text)
            self.assertEqual((data["status"], data["searched_count"]), (status, 44))

    def test_empty_visibility_does_not_disclose_guides(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(GUIDES, root / "entries/type-guide")
            write(root / "visibility_scopes.json", ["public", "restricted"])
            snapshot(root, "1")
            hidden = self.query("--scope", "restricted", "--text", "action-platformer", root=root)
            self.assertEqual((hidden["status"], hidden["candidates"]), ("zero_hit", []))
            self.assertNotIn("searched_count", hidden)

    def test_guide_rejects_incomplete_gaps_and_unpinned_source(self):
        row = read(GUIDES / "action-platformer/0.1.0/entry.json")
        row["details"]["known_gaps"].pop()
        with self.assertRaisesRegex(ValueError, "placeholder"):
            GUIDE.validate_archive(ROOT, row)
        row["provenance"]["revision"] = "main"
        with self.assertRaisesRegex(ValueError, "source pin"):
            GUIDE.validate(row)

    def test_guides_and_modules_cannot_fill_primary_slot(self):
        hit = self.query("--filter", "primary_eligible=true", kind="type-guide,module")
        self.assertEqual(hit["status"], "zero_hit")
        for plugin, path in [(GUIDE, GUIDES / "action-platformer/0.1.0/entry.json"),
                             (module, ROOT / "entries/module/ui.score_display/0.1.0/entry.json")]:
            row = read(path)
            row["facets"]["primary_eligible"] = True
            with self.assertRaises(ValueError):
                plugin.validate(row)
