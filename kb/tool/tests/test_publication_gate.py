"""Publication checks must exercise the default reader (ADR-0033, ADR-0047)."""
import unittest

if __package__:
    from .support import Case, SAMPLE, cli, parse, write
else:
    from support import Case, SAMPLE, cli, parse, write

from local_kb.admin_decide import decide
from local_kb.admin_snapshot import snapshot


class PublicationTests(Case):
    def setUp(self):
        super().setUp()
        self.old = snapshot(self.root, "1")
        decide(self.root, SAMPLE, "candidate", "published", "reviewer",
               "2026-12-25", "Test publication", "2")
        self.current = parse(self.pointer.read_bytes())

    def gate(self, reason=None):
        for args in [("validate",), ("export-readonly", "--output", str(self.temp / "out"))]:
            with self.subTest(command=args[0]):
                r = cli(*args, root=self.root, script="local_kb_admin.py")
                if reason is None:
                    self.assertEqual(r.returncode, 0, r.stderr)
                else:
                    self.assertNotEqual(r.returncode, 0)
                    self.assertIn(reason, r.stderr.decode())
                    self.assertFalse((self.temp / "out").exists())
        for pointer, lifecycle in [(self.old, "candidate"), (self.current, "published")]:
            result = cli("open", SAMPLE, "--snapshot", pointer["snapshot_id"], root=self.root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(parse(result.stdout)["entry"]["lifecycle"], lifecycle)

    def test_default_and_frozen_agree_after_publication(self):
        self.gate()
        result = parse(cli("open", SAMPLE, root=self.root).stdout)
        self.assertEqual(result["entry"]["lifecycle"], "published")

    def test_missing_pointer(self):
        self.pointer.unlink()
        self.gate("current.json")

    def test_valid_pointer_before_publication(self):
        write(self.pointer, self.old)
        self.gate("publication decisions")

    def test_incorrect_digest(self):
        write(self.pointer, dict(self.current, catalog_sha256="0" * 64))
        self.gate("pointer mismatch")
