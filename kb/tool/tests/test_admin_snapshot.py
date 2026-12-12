"""Activation and historical freezes, ADR-0033."""
import os
from unittest.mock import patch
import unittest

if __package__:
    from .support import Case, SAMPLE, ABSENT, RETIRED, digest, read, write, cli
else:
    from support import Case, SAMPLE, ABSENT, RETIRED, digest, read, write, cli

from local_kb.admin_snapshot import snapshot, validate_root
from local_kb.catalog import load_catalog


class SnapshotTests(Case):
    def test_reuse_append_and_pointer(self):
        first = snapshot(self.root, "1")
        self.assertEqual(first, snapshot(self.root, "1"))
        self.assertEqual(first, read(self.pointer))
        self.assertEqual(first["catalog_sha256"],
                         digest((self.snaps / first["snapshot_id"] / "catalog.json").read_bytes()))
        second = snapshot(self.root, "2")
        self.assertEqual(read(self.snaps / "index.json"), [first["snapshot_id"], second["snapshot_id"]])
        self.assertEqual(load_catalog(self.root, first["snapshot_id"])["catalog_version"], "1")
        (self.snaps / first["snapshot_id"]).rename(self.temp / "lost")
        with self.assertRaisesRegex(ValueError, "index"):
            validate_root(self.root)

    def test_uac_16_registered_version_immutable(self):
        snapshot(self.root, "1")
        self.source().with_name("body.md").write_bytes(b"changed")
        result = cli("snapshot", "--catalog-version", "2", root=self.root, script="local_kb_admin.py")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"new version", result.stderr)
        self.update(files=[dict(path="body.md", sha256=digest(b"changed"))])
        with self.assertRaisesRegex(ValueError, "new version"):
            snapshot(self.root, "2")

    def test_missing_freeze(self):
        snapshot(self.root, "1")
        self.update(ABSENT, archive_state="present")
        with self.assertRaisesRegex(ValueError, "restore"):
            snapshot(self.root, "2")
        self.update(ABSENT, archive_state="missing", title="Change")
        with self.assertRaisesRegex(ValueError, "metadata"):
            validate_root(self.root)

    def test_snapshot_contention(self):
        def competing_writer(root):
            other = cli("snapshot", "--catalog-version", "2", root=root, script="local_kb_admin.py")
            self.assertNotEqual(other.returncode, 0)
            self.assertIn(b"already in progress", other.stderr)
            return validate_root(root)

        with patch("local_kb.admin_snapshot.validate_root", competing_writer):
            first = snapshot(self.root, "1")
        second = snapshot(self.root, "2")
        self.assertEqual(read(self.snaps / "index.json"), [first["snapshot_id"], second["snapshot_id"]])

    def test_pointer_locked(self):
        old = snapshot(self.root, "1")
        replace = os.replace
        attempts = []

        def locked(source, target):
            self.assertEqual(source.parent, self.snaps)
            if target == self.pointer:
                attempts.append(1)
                raise PermissionError
            replace(source, target)

        with patch("local_kb.admin_snapshot.os.replace", locked):
            with self.assertRaises(PermissionError):
                snapshot(self.root, "2")
        self.assertTrue(1 < len(attempts) <= 8)
        self.assertEqual(read(self.pointer), old)
        self.assertEqual(sorted(p.name for p in self.snaps.iterdir() if p.is_file()),
                         ["current.json", "index.json"])
        snapshot(self.root, "2")

    def test_index_replace_failure_is_recoverable(self):
        old = snapshot(self.root, "1")
        with patch("local_kb.admin_snapshot.os.replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                snapshot(self.root, "2")
        self.assertEqual(read(self.pointer), old)
        self.assertEqual(read(self.snaps / "index.json"), [old["snapshot_id"]])
        validate_root(self.root)
        snapshot(self.root, "2")

    def test_verification_summary_pinned_and_attachment_frozen(self):
        before = snapshot(self.root, "1")
        path = self.root / "verifications/capability/demo.sample/1.0.0/VR-20261212-01.json"
        path.parent.mkdir(parents=True)
        attachment = path.with_name("capture.png")
        attachment.write_bytes(b"sample")
        write(path, dict(schema="local-kb.verification.v1", engine_version="4.5", os="Windows",
                         run_mode="visual-capture", evidence_level="repo-verified", result="pass",
                         attachments=[dict(path="capture.png", sha256=digest(b"sample"))],
                         raw_log="kb/verify/run.log"))
        snapshot(self.root, "2")
        old = self.expect("ok", SAMPLE, "--snapshot", before["snapshot_id"], root=self.root)
        self.assertEqual(old["entry"]["verification_summary"], [])
        attachment.write_bytes(b"changed")
        new = self.expect("ok", SAMPLE, root=self.root)
        self.assertEqual(new["entry"]["verification_summary"][0]["result"], "pass")
        with self.assertRaisesRegex(ValueError, "attachment"):
            validate_root(self.root)
        attachment.write_bytes(b"sample")
        write(path, dict(read(path), result="fail"))
        with self.assertRaisesRegex(ValueError, "frozen"):
            validate_root(self.root)

    def test_decisions(self):
        record = read(self.decision)
        for changes in (dict(from_status="published"), dict(to_status="candidate"),
                        dict(ref=ABSENT, to_status="published"), dict(ref="other@1.0.0")):
            write(self.decision, dict(record, **changes))
            with self.assertRaises(ValueError):
                snapshot(self.root, "1")
        write(self.decision, record)
        snapshot(self.root, "1")
        rows = {r["ref"]: r["lifecycle"] for r in load_catalog(self.root)["entries"]}
        self.assertEqual((rows[SAMPLE], rows[RETIRED]), ("candidate", "retired"))
        self.decision.unlink()
        with self.assertRaisesRegex(ValueError, "decision"):
            snapshot(self.root, "2")

    def test_numeric_order_and_date(self):
        record = read(self.decision)
        self.decision.unlink()
        write(self.decision.with_name("DR-9999.json"), dict(record, to_status="published"))
        last = self.decision.with_name("DR-10000.json")
        write(last, dict(record, from_status="published"))
        validate_root(self.root)
        write(last, dict(record, from_status="published", date="2025-01-01"))
        with self.assertRaisesRegex(ValueError, "date"):
            validate_root(self.root)
        write(last.with_name("DR-010000.json"), record)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_root(self.root)


if __name__ == "__main__":
    unittest.main()
