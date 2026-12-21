"""GDScript build, pre-restoration replay and smoke evidence, ADR-0033/35/36."""
from io import BytesIO
from pathlib import Path
import shutil
import stat
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZIP_STORED, ZipFile, ZipInfo

if __package__:
    from .support import TOOL, cli, digest, parse, read, write
else:
    from support import TOOL, cli, digest, parse, read, write

from local_kb import admin_verify
from local_kb.admin_snapshot import snapshot, validate_root
from local_kb.admin_template import (TEMPLATE, VERSION, archive_files, check_source,
                                     distribution, load_template)
from local_kb.paths import reject_link

BASE = Path("entries/engineering-template") / TEMPLATE
DIST = f"{TEMPLATE}-{VERSION}.zip"


class PackTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "kb"
        self.project = self.root / BASE / VERSION
        shutil.copytree(TOOL.parent / BASE / VERSION, self.project,
                        ignore=shutil.ignore_patterns("artifacts", ".godot", "__pycache__"))

    def replace_registered(self, name, data):
        (self.project / name).write_bytes(data)
        path = self.project / "entry.json"
        entry = read(path)
        for file in entry["files"]:
            if file["path"] == name:
                file["sha256"] = digest(data)
        write(path, entry)

    def test_uac_01_pre_restoration_replay(self):
        missing = BASE / "0.1.0/entry.json"
        write(self.root / missing, dict(read(TOOL.parent / missing), archive_state="missing", files=[]))
        snapshot(self.root, "2026.12.0")
        response = cli("open", f"{TEMPLATE}@{VERSION}", root=self.root)
        self.assertEqual(response.returncode, 0, response.stderr)
        value = parse(response.stdout)
        self.assertEqual(value["status"], "ok")
        path = (BASE / VERSION / DIST).as_posix()
        self.assertEqual(value["entry"]["files"][path], digest((self.root / path).read_bytes()))
        response = cli("open", f"{TEMPLATE}@0.1.0", root=self.root)
        self.assertEqual(response.returncode, 4)
        self.assertEqual(parse(response.stdout)["status"], "unavailable")

    def test_cli_reproducible_registration_and_manifest(self):
        def build():
            result = cli("build-template", root=self.root, script="local_kb_admin.py")
            self.assertEqual(result.returncode, 0, result.stderr)
            path = TOOL.parents[1] / parse(result.stdout)["path"]
            self.assertTrue(path.is_relative_to(TOOL.parents[1] / "artifacts/kb/build"))
            return path.read_bytes()

        (self.project / "src/artifacts").mkdir()
        (self.project / "src/artifacts/temp.txt").write_bytes(b"ignored")
        data = build()
        self.assertEqual(data, build())
        self.assertEqual(data, (self.project / DIST).read_bytes())
        with ZipFile(BytesIO(data)) as archive:
            self.assertEqual(archive.namelist(), sorted(archive.namelist(), key=lambda p: p.split("/")))
            for info in archive.infolist():
                self.assertEqual(info.compress_type, ZIP_STORED)
                self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual((info.create_system, info.external_attr), (3, 0o100644 << 16))
            manifest = parse(archive.read("template-manifest.json"))
            self.assertEqual({row["path"]: row["sha256"] for row in manifest["files"]},
                             {n: digest(archive.read(n)) for n in archive.namelist()
                              if n != "template-manifest.json"})

    def test_registration_cannot_rehash_away_drift(self):
        for name, data, reason in [
            (DIST, b"other archive", "distribution differs"),
            ("original.zip", b"other source", "original archive mismatch"),
            ("src/README.md", b"edited", "source differs"),
            ("src/project.godot", b"config_version=5\r\n", "CRLF"),
            ("src/scripts/main.gd", b'load("/tmp/input")', "external path"),
        ]:
            with self.subTest(name=name):
                original = (self.project / name).read_bytes()
                self.replace_registered(name, data)
                for operation in (validate_root, load_template):
                    with self.assertRaisesRegex(ValueError, reason):
                        operation(self.root)
                self.replace_registered(name, original)

    def test_minimal_boundaries(self):
        for snippet in [b'OS.execute("app")', b'OS . execute ("app")', b'"http://host"',
                        b'load("res://../hidden")', b'load("C:\\\\temp")', b'load("folder/a")',
                        b'load("https://host/game.gd")', b'preload("user://script.gd")',
                        b'FileAccess.open("https://host/file", 1)', b'FileAccess.open("file.txt", 1)',
                        b'load("file://host")']:
            with self.subTest(snippet=snippet), self.assertRaises(ValueError):
                check_source("script.gd", snippet)
        for name in ("../unsafe", "foo/../bar", "template-manifest.json", "\u03b1.txt"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                distribution({name: b""}, VERSION)
        with patch.object(Path, "lstat") as lstat:
            lstat.return_value.st_mode = stat.S_IFLNK
            with self.assertRaises(ValueError):
                reject_link(self.project / "src")
        check_source("export_presets.cfg", b'export_path="artifacts/windows/game.exe"')

    def test_unknown_template_cannot_skip_archive_validation(self):
        later = self.project.with_name("0.1.2") / "entry.json"
        write(later, dict(read(self.project / "entry.json"), version="0.1.2", files=[]))
        with self.assertRaisesRegex(ValueError, "unregistered template version"):
            validate_root(self.root)

    def test_failed_record_write_leaves_no_broken_verification(self):
        row, _ = load_template(self.root)
        record = dict(schema="local-kb.verification.v1", engine_version="test", os="Windows",
                      run_mode="headless", evidence_level="repo-verified", attachments=[],
                      raw_log="kb/verify/input.log", result="fail")
        first = admin_verify.append_record(self.root, row, record)
        with patch.object(admin_verify, "canonical", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                admin_verify.append_record(self.root, row, record)
        self.assertEqual(list(self.root.rglob("VR-*.json")), [self.root / first])
        validate_root(self.root)

    def test_bad_archive_paths_identity_and_manifest(self):
        for name, mode, reason in [("../unsafe", 0o100644, "unsafe path"),
                                   ("SYMLINK", 0o120777, "member type"),
                                   ("script.GD", 0o100644, "duplicate"),
                                   ("x", 0o100644, "manifest mismatch")]:
            buffer = BytesIO(distribution({"script.gd": b""}, VERSION))
            with ZipFile(buffer, "a") as archive:
                info = ZipInfo(name)
                info.external_attr = mode << 16
                archive.writestr(info, b"")
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, reason):
                archive_files(buffer.getvalue(), VERSION)
        with self.assertRaisesRegex(ValueError, "identity"):
            archive_files((self.project / DIST).read_bytes(), "0.1.0")

    def test_verification_isolated_and_appends_even_on_smoke_failure(self):
        source = self.project / "src/project.godot"
        before = source.read_bytes()
        with (patch.object(admin_verify, "preflight", return_value=("editor", "version", None)),
              patch.object(admin_verify, "smoke", side_effect=ValueError("failed assertion")),
              patch.dict("os.environ", APPDATA=str(self.root.parent))):
            for _ in range(2):
                with self.assertRaisesRegex(ValueError, "verification failed"):
                    admin_verify.verify_template(self.root, None)
        records = sorted(self.root.rglob("VR-*.json"))
        self.assertEqual(len(records), 2)
        paths = set()
        for path in records:
            record = read(path)
            self.assertEqual((record["engine_version"], record["run_mode"], record["result"]),
                             ("version", "headless", "fail"))
            run = (TOOL.parents[1] / "logs" / record["raw_log"]).parent
            paths.add(run)
            self.assertTrue(run.is_relative_to(TOOL.parents[1] / "logs/kb/verify"))
            config = (run / "project/project.godot").read_text(encoding="utf-8")
            self.assertIn(f'config/custom_user_dir_name="{run.name}"', config)
            self.assertIn(f'config/name="{run.name}"', config)
        self.assertEqual(len(paths), 2)
        self.assertEqual(source.read_bytes(), before)
        validate_root(self.root)
