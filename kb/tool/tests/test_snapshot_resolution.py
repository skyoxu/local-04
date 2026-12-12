"""No fallback, validated bytes and root priority, ADR-0033/34."""
import json
import unittest
from unittest.mock import patch

if __package__:
    from .support import Case, SAMPLE, PIN, FIXTURES, FIXTURE, cli, digest, write
else:
    from support import Case, SAMPLE, PIN, FIXTURES, FIXTURE, cli, digest, write

from local_kb.admin_snapshot import snapshot
from local_kb.paths import checked


class SnapshotResolutionTests(Case):
    def test_no_fallback(self):
        with patch("local_kb.catalog.checked", wraps=checked) as access:
            self.expect("snapshot_missing", "unknown@1.0.0", "--snapshot", PIN)
            access.assert_called_once_with(FIXTURE, f"snapshots/{PIN}/catalog.json")
        for root in (FIXTURES / "empty", self.temp / "none"):
            self.expect("no_catalog", SAMPLE, root=root)
            self.expect("snapshot_missing", SAMPLE, "--snapshot", PIN, root=root)
        pin = snapshot(self.root, "1")["snapshot_id"]
        self.pointer.write_bytes(b"{")
        self.expect("no_catalog", SAMPLE, root=self.root)
        self.expect("ok", SAMPLE, "--snapshot", pin, root=self.root)

    def test_corruption(self):
        pointer = snapshot(self.root, "1")
        pin = pointer["snapshot_id"]
        catalog = self.snaps / pin / "catalog.json"
        original = catalog.read_bytes()
        for raw in (original.replace(b"\n", b"\r\n"), b"\xef\xbb\xbf" + original,
                    json.dumps(json.loads(original), indent=4).encode(),
                    original.replace(b"candidate", b"published")):
            catalog.write_bytes(raw)
            write(self.pointer, dict(pointer, catalog_sha256=digest(raw)))
            self.expect("no_catalog", SAMPLE, root=self.root)
            self.expect("snapshot_missing", SAMPLE, "--snapshot", pin, root=self.root)
        catalog.write_bytes(original)
        for change in (dict(snapshot_id="../escape"), dict(catalog_version="2"),
                       dict(catalog_sha256="0"*64)):
            write(self.pointer, dict(pointer, **change))
            self.expect("no_catalog", SAMPLE, root=self.root)

    def test_root_precedence(self):
        self.assertEqual(cli("open", SAMPLE, root=None, LOCAL_KB_ROOT=str(FIXTURE)).returncode, 0)
        self.assertEqual(cli("open", SAMPLE, LOCAL_KB_ROOT=str(self.temp)).returncode, 0)
        self.assertEqual(cli("open", SAMPLE, root=None, LOCAL_KB_ROOT="").returncode, 4)


if __name__ == "__main__":
    unittest.main()
