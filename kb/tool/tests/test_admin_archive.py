"""One-shot archive recovery and portable distribution, ADR-0033/34/36."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from .support import ABSENT, FIXTURE, TOOL, Case, cli, digest, read, write
else:
    from support import ABSENT, FIXTURE, TOOL, Case, cli, digest, read, write

from local_kb.admin_archive import restore_archive
from local_kb.admin_readonly import export_readonly
from local_kb.admin_snapshot import ActivationPending, snapshot, validate_root
from local_kb.admin_template import TEMPLATE

ADMIN = "local_kb_admin.py"
REF = TEMPLATE + "@0.1.0"
BASE = Path("entries/engineering-template") / TEMPLATE / "0.1.0"
ARGS = ("--decider", "Test administrator", "--date", "2026-12-12", "--reason", "Recover original",
        "--catalog-version", "2")


def portable(root, *args, stdin=b"", script="local_kb.py"):
    env = {k: v for k, v in os.environ.items() if k not in ("LOCAL_KB_ROOT", "PYTHONPATH")}
    return subprocess.run([sys.executable, str(root / "tool" / script), *args], env=env,
                          capture_output=True, input=stdin, cwd=root.parent, timeout=20)


class RestoreTests(Case):
    def setUp(self):
        super().setUp()
        self.original = self.temp / "archive.zip"
        self.original.write_bytes(b"synthetic version")
        self.pin = snapshot(self.root, "1")["snapshot_id"]

    def restore(self):
        return restore_archive(self.root, ABSENT, self.original, "Test", "2026-12-12", "Recover", "2")

    def test_uac_19_unverified_provenance_in_pinned_results(self):
        result = self.restore()
        record = read(self.root / result["decision"])
        self.assertTrue(record["original_unverified"])
        self.assertEqual(record["archive_sha256"], digest(self.original.read_bytes()))
        self.expect("unavailable", ABSENT, "--snapshot", self.pin, root=self.root)
        item = self.expect("ok", ABSENT, root=self.root)["entry"]
        self.assertEqual(item["lifecycle"], "candidate")
        self.assertTrue(item["details"]["archive_restoration"]["original_unverified"])
        query = json.loads(cli("query", "--kind", "capability", "--text", "demo.absent",
                               root=self.root).stdout)
        self.assertTrue(query["candidates"][0]["details"]["archive_restoration"]["original_unverified"])
        with self.assertRaisesRegex(ValueError, "missing registered"):
            self.restore()
        self.assertEqual(snapshot(self.root, "2"), result["pointer"])
        write(self.decision.with_name("DR-0003.json"), record)
        with self.assertRaisesRegex(ValueError, "duplicate restore"):
            validate_root(self.root)

    def test_uac_19_bad_provenance_and_unrecorded_recovery(self):
        path = self.root / self.restore()["decision"]
        record = read(path)
        write(path, dict(record, original_unverified=False))
        with self.assertRaisesRegex(ValueError, "invalid provenance"):
            validate_root(self.root)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "explicit restore"):
            validate_root(self.root)

    def test_uac_19_failed_activation_can_retry(self):
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        replace = os.replace

        def locked(source, target):
            if target == self.pointer:
                raise PermissionError("locked")
            replace(source, target)

        with patch("local_kb.admin_snapshot.os.replace", locked), self.assertRaises(PermissionError):
            self.restore()
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.restore()
        self.expect("ok", ABSENT, root=self.root)

    def test_uac_19_pending_activation_keeps_complete_snapshot(self):
        replace = os.replace
        failed = False

        def locked(source, target):
            nonlocal failed
            if target == self.pointer or failed:
                failed = True
                raise PermissionError("locked")
            replace(source, target)

        with patch("local_kb.admin_snapshot.os.replace", locked), self.assertRaises(ActivationPending):
            self.restore()
        self.expect("unavailable", ABSENT, root=self.root)
        snapshot(self.root, "2")
        self.expect("ok", ABSENT, root=self.root)
        with self.assertRaisesRegex(ValueError, "missing registered"):
            self.restore()

    def test_uac_19_decision_lock_during_cleanup(self):
        self.check_cleanup_lock("DR-0002.json")

    def test_uac_19_original_lock_during_cleanup(self):
        self.check_cleanup_lock("original.zip")

    def check_cleanup_lock(self, blocked):
        replace = os.replace
        unlink = Path.unlink

        def locked(source, target):
            if target == self.pointer:
                raise PermissionError("locked")
            replace(source, target)

        def blocked_unlink(path, *args, **kwargs):
            if path.name == blocked:
                raise PermissionError("locked")
            return unlink(path, *args, **kwargs)

        with patch("local_kb.admin_snapshot.os.replace", locked), patch.object(
                Path, "unlink", blocked_unlink), self.assertRaises(ActivationPending):
            self.restore()
        self.expect("unavailable", ABSENT, root=self.root)
        snapshot(self.root, "2")
        self.expect("ok", ABSENT, root=self.root)

    def test_uac_19_retired_across_copies(self):
        ref = "demo.sample@1.0.0"
        result = cli("decide", ref, *ARGS, "--from-status", "candidate", "--to-status", "retired",
                     root=self.root, script=ADMIN)
        self.assertEqual(result.returncode, 0, result.stderr)
        copy = self.temp / "retired"
        export_readonly(self.root, copy)
        for stamp in ([], ["--snapshot", self.pin]):
            for args in (["open", ref], ["query", "--kind", "capability", "--text", "demo.sample"]):
                source = cli(*args, *stamp, root=self.root)
                shipped = portable(copy, *args, *stamp)
                self.assertEqual(source.returncode, 0)
                self.assertEqual((shipped.returncode, shipped.stdout), (0, source.stdout))
                result = json.loads(shipped.stdout)
                if args[0] == "open":
                    self.assertEqual(result["entry"]["retired"], not stamp)
                else:
                    self.assertEqual(result["status"], "hit" if stamp else "zero_hit")

    def test_uac_19_deferred_entry_rollback_keeps_decision(self):
        replace = os.replace
        failed = False

        def locked(source, target):
            nonlocal failed
            if target == self.pointer or (failed and target == self.source(ABSENT)):
                failed = True
                raise PermissionError("locked")
            replace(source, target)

        with patch("local_kb.admin_snapshot.os.replace", locked), self.assertRaises(ActivationPending):
            self.restore()
        self.expect("unavailable", ABSENT, root=self.root)
        snapshot(self.root, "2")
        self.expect("ok", ABSENT, root=self.root)
        with self.assertRaisesRegex(ValueError, "missing registered"):
            self.restore()

    def test_uac_19_reject_premature_publish(self):
        self.restore()
        root = self.root / "decisions"
        restored = read(root / "DR-0002.json")
        write(root / "DR-0003.json", restored)
        write(root / "DR-0002.json", dict(read(self.decision), ref=ABSENT, from_status="candidate",
                                          to_status="published"))
        with self.assertRaisesRegex(ValueError, "publish before restoration"):
            validate_root(self.root)

    def test_uac_19_multifile_archive_safety(self):
        from zipfile import ZipFile
        with ZipFile(self.original, "w") as bundle:
            bundle.writestr("../escape", b"x")
        with self.assertRaises(ValueError):
            self.restore()
        with ZipFile(self.original, "w") as bundle:
            bundle.writestr("a" * 90 + "/a.txt", b"x")
        with self.assertRaises(ValueError):
            self.restore()
        validate_root(self.root)
        with ZipFile(self.original, "w") as bundle:
            bundle.writestr("docs/body.md", b"demo")
            bundle.writestr("license.txt", b"test")
        self.restore()
        self.assertEqual(len(self.expect("ok", ABSENT, root=self.root)["entry"]["files"]), 2)

    def test_uac_19_restore_guide(self):
        root = self.temp / "guide"
        source = next((TOOL.parent / "entries/type-guide").glob("*/0.1.0/entry.json"))
        folder = root / source.parent.relative_to(TOOL.parent)
        entry = dict(read(source), archive_state="missing", files=[])
        write(folder / "entry.json", entry)
        ref = entry["id"] + "@" + entry["version"]
        snapshot(root, "1")
        body = source.with_name("body.md")
        restore_archive(root, ref, body, "Test", "2026-12-12", "Recover", "2")
        self.assertEqual((folder / "body.md").read_bytes(), body.read_bytes())
        self.expect("ok", ref, root=root)

    def test_uac_19_only_frozen_data_and_shared_attachments(self):
        draft = self.source().parent.with_name("2.0.0") / "entry.json"
        sample = read(self.source())
        write(draft, dict(sample, version="2.0.0", files=[]))
        vr = self.root / "verifications/capability/demo.sample/1.0.0"
        vr.mkdir(parents=True)
        record = dict(schema="local-kb.verification.v1", os="Windows", engine_version="4.5.1",
                      run_mode="headless", evidence_level="upstream-claim", result="pass",
                      attachments=[dict(path="shared.txt", sha256=digest(b"data"))])
        (vr / "shared.txt").write_bytes(b"data")
        for i in (1, 2):
            write(vr / f"VR-20261212-{i:02d}.json", record)
        copy = self.temp / "before"
        export_readonly(self.root, copy)
        self.assertFalse((copy / draft.relative_to(self.root)).exists())
        self.assertFalse((copy / vr.relative_to(self.root)).exists())
        snapshot(self.root, "2")
        copy = self.temp / "after"
        self.assertNotIn("output", export_readonly(self.root, copy))
        self.assertEqual((copy / vr.relative_to(self.root) / "shared.txt").read_bytes(), b"data")

    def test_uac_19_template_once_and_pinned_export(self):
        root = self.temp / "real"
        folder = root / BASE
        source = TOOL.parent / BASE
        archive = source / "original.zip"
        write(folder / "entry.json", dict(read(source / "entry.json"), archive_state="missing", files=[]))
        pin = snapshot(root, "1")["snapshot_id"]
        args = ["restore-archive", REF, *ARGS, "--archive"]
        bad = cli(*args, self.original, root=root, script=ADMIN)
        self.assertEqual(bad.returncode, 1)
        self.assertIn(b"digest mismatch", bad.stderr)
        self.assertFalse((folder / "original.zip").exists())
        success = cli(*args, archive, root=root, script=ADMIN)
        self.assertEqual(success.returncode, 0, success.stderr)
        self.assertFalse(json.loads(success.stdout)["record"]["original_unverified"])
        self.assertEqual((folder / "original.zip").read_bytes(), archive.read_bytes())
        self.assertEqual(cli(*args, archive, root=root, script=ADMIN).returncode, 1)
        copy = self.temp / "reader"
        export_readonly(root, copy)
        for flags, code in [([], 0), (["--snapshot", pin], 4)]:
            current = cli("open", REF, *flags, root=root)
            shipped = portable(copy, "open", REF, *flags)
            self.assertEqual(current.returncode, code, current.stderr)
            self.assertEqual((shipped.returncode, shipped.stdout), (code, current.stdout))


class DistributionTests(unittest.TestCase):
    def test_uac_19_clean_distribution_and_shared_cases(self):
        with TemporaryDirectory() as temp:
            copy = Path(temp) / "local kb"
            result = cli("export-readonly", "--output", copy, root=FIXTURE, script=ADMIN)
            self.assertEqual(result.returncode, 0, result.stderr)
            for p in copy.rglob("*"):
                self.assertNotIn(p.name, {"decisions", "fixtures", "tests", "__pycache__", ADMIN})
                self.assertFalse(p.name.startswith("admin_"))
            manifest = read(FIXTURE / "cases.json")
            corrupt = Path(temp) / "corrupt"
            target = corrupt / "snapshots" / manifest["snapshot_id"] / "catalog.json"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"{")
            shutil.copyfile(copy / "snapshots/current.json", corrupt / "snapshots/current.json")
            for case in manifest["cases"]:
                args = list(case["args"])
                if case["root"] != FIXTURE.name:
                    args.extend(["--kb-root", Path(temp) / case["root"]])
                if case.get("external_log"):
                    args.extend(["--log", Path(temp) / "external.json"])
                with self.subTest(case=case["name"]):
                    p = portable(copy, *args, stdin=case.get("stdin", "").encode("utf-8"))
                    self.assertEqual(p.returncode, case["code"], p.stderr)
                    self.assertEqual(p.stdout, (FIXTURE / case["expected"]).read_bytes())
            with self.assertRaises(ValueError):
                export_readonly(FIXTURE, copy)
            with self.assertRaises(ValueError):
                export_readonly(FIXTURE, FIXTURE / "nested")

    def test_formal_aliases_and_history(self):
        with TemporaryDirectory() as temp:
            copy = Path(temp) / "dist"
            export_readonly(TOOL.parent, copy)
            for script, args in [("open_recipe.py", ["recipe.timer_score_display@0.1.0"]),
                                 ("lookup_debug.py", ["\u9ad8\u901f\u7a7f\u5899"]),
                                 ("local_kb.py", ["open", REF, "--snapshot", "kbs-beb6720e79f76439"])]:
                direct = portable(TOOL.parent, *args, script=script)
                shipped = portable(copy, *args, script=script)
                self.assertEqual(direct.returncode, 4 if args[0] == "open" else 0)
                self.assertEqual((shipped.returncode, shipped.stdout), (direct.returncode, direct.stdout))
