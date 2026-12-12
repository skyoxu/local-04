"""Exact opens, transitive integrity, and retirement (ADR-0033)."""
import unittest
from unittest.mock import patch
from pathlib import Path

if __package__:
    from .support import Case, SAMPLE, ABSENT, RETIRED, COMPOSITE, FIXTURE, digest, read, write
else:
    from support import Case, SAMPLE, ABSENT, RETIRED, COMPOSITE, FIXTURE, digest, read, write

from local_kb.admin_snapshot import snapshot
from local_kb.catalog import load_catalog, snapshot_id


class OpenTests(Case):
    def test_uac_01_open_ok(self):
        entry = self.expect("ok", SAMPLE)["entry"]
        self.assertEqual(entry["lifecycle"], "candidate")
        self.assertEqual(entry["path"], "entries/capability/demo.sample/1.0.0")
        self.assertEqual(entry["provenance"]["revision"], "1.0.0")
        self.assertEqual(entry["files"][entry["path"] + "/body.md"],
                         digest((FIXTURE / entry["path"] / "body.md").read_bytes()))

    def test_exact_only(self):
        for status, ref in (("id_missing", "unknown@1.0.0"), ("version_missing", "demo.sample@1.0.1")):
            result = self.expect(status, ref)
            self.assertEqual(result["snapshot_id"], result["searched_scope"]["snapshot_id"])
            self.assertNotIn("entry", result)

    def test_uac_19_open_retired(self):
        entry = self.expect("ok", RETIRED)["entry"]
        self.assertTrue(entry["retired"])
        self.assertEqual(entry["lifecycle"], "retired")
        self.assertEqual(self.expect("ok", COMPOSITE)["entry"]["retired_dependencies"], [RETIRED])

    def test_uac_19_missing_original_lists_items(self):
        self.assertEqual(self.expect("unavailable", ABSENT)["missing"],
                         [dict(ref=ABSENT, path="", reason="archive_missing")])
        self.update(dependencies=[COMPOSITE, ABSENT])
        snapshot(self.root, "1")
        self.source().with_name("body.md").unlink()
        self.source(RETIRED).with_name("body.md").write_bytes(b"changed")
        self.source(COMPOSITE).unlink()
        result = self.expect("unavailable", SAMPLE, root=self.root)
        self.assertEqual([(i["ref"], i["reason"]) for i in result["missing"]],
                         [(ABSENT, "archive_missing"), (COMPOSITE, "file_missing"),
                          (RETIRED, "digest_mismatch"), (SAMPLE, "file_missing")])
        self.assertEqual(self.expect("unavailable", RETIRED, root=self.root)["lifecycle"], "retired")

    def test_diamond_cycle_and_unregistered_dependency(self):
        self.update(dependencies=[COMPOSITE, RETIRED])
        snapshot(self.root, "1")
        self.expect("ok", SAMPLE, root=self.root)
        catalog = load_catalog(self.root)
        row = next(r for r in catalog["entries"] if r["ref"] == RETIRED)
        row["dependencies"] = [SAMPLE, "unknown@1.0.0"]
        self.update(RETIRED, dependencies=row["dependencies"])
        row["entry_sha256"] = digest(self.source(RETIRED).read_bytes())
        catalog["snapshot_id"] = pin = snapshot_id(catalog)
        write(self.snaps / pin / "catalog.json", catalog)
        missing = self.expect("unavailable", SAMPLE, "--snapshot", pin, root=self.root)["missing"]
        self.assertEqual(missing, [dict(ref=SAMPLE, path="", reason="dependency_cycle"),
                                   dict(ref="unknown@1.0.0", path="", reason="dependency_missing")])

    def test_reparse_point_on_parent_blocks_entry(self):
        snapshot(self.root, "1")
        lstat = Path.lstat

        def linked(path):
            info = lstat(path)
            if path == self.source().parent:
                return type("Link", (), {"st_file_attributes": 1024, "st_mode": info.st_mode})
            return info

        with patch.object(Path, "lstat", linked):
            value = self.expect("unavailable", SAMPLE, root=self.root)
        self.assertEqual([issue["reason"] for issue in value["missing"]],
                         ["file_unreadable", "file_unreadable"])

    def test_ignores_extra_files_but_requires_exact_case(self):
        snapshot(self.root, "1")
        self.source().with_name("stray").write_bytes(b"extra")
        self.expect("ok", SAMPLE, root=self.root)
        path = self.source().with_name("body.md")
        path.rename(path.with_name("BODY.md"))
        self.expect("unavailable", SAMPLE, root=self.root)


if __name__ == "__main__":
    unittest.main()
