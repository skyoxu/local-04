"""Windows export orchestration and negative controls, ADR-0035."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from .support import TOOL, read
else:
    from support import TOOL, read

from local_kb import admin_exports as exports
from local_kb.admin_template import load_template
from local_kb.admin_verify import ENGINE


class ExportTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "kb"
        self.root.mkdir()
        self.run_dir = self.root.parent / "logs/kb/verify/case"
        self.run_dir.mkdir(parents=True)
        row, self.data = load_template(TOOL.parent)
        self.built = []
        self.wrong_pack = False
        for field, value in (
            ("ROOT", self.root),
            ("run_directory", lambda op: self.run_dir),
            ("load_template", lambda root: (row, self.data)),
            ("preflight", lambda option, run: ("engine", ENGINE + ".official", ENGINE)),
            ("run_engine", self.fake_engine),
        ):
            replacement = patch.object(exports, field, value)
            replacement.start()
            self.addCleanup(replacement.stop)
        env = patch.dict("os.environ", APPDATA=str(self.root.parent))
        env.start()
        self.addCleanup(env.stop)

    def fake_engine(self, engine, cwd, log, *args):
        self.assertIn("--headless", args)
        if "--export-release" in args or "--export-pack" in args:
            path = args[-1]
            path.write_bytes(b"fake")
            if path.suffix == ".exe":
                self.built.append((cwd.name, path.relative_to(cwd).as_posix()))
                path.with_suffix(".pck").write_bytes(b"fake")
            return ""
        if "--main-pack" in args or "--log-file" in args:
            self.assertFalse(any(cwd.iterdir()))
            self.assertEqual(self.built, [(name, "artifacts/windows/demo/game.exe")
                                          for name in ("A", "B", "sample")])
            artifact = args[2] if "--main-pack" in args else engine
            name = artifact.parents[3].name
            if self.wrong_pack and name == "A" and artifact.name == "package.pck":
                name = "B"
        else:
            name = cwd.name
        marker = "[original]" if name == "sample" else "[export]"
        text = f"Godot Engine v{ENGINE}.official - test\n{marker} case-{name}\n"
        if "--log-file" in args:
            args[2].write_text(text, encoding="utf-8", newline="\n")
        else:
            log.write_text(text, encoding="utf-8", newline="\n")
        return text

    def test_UAC_14b_siblings_export_before_launch_and_have_distinct_identities(self):
        result = exports.verify_exports(self.root, None)
        installed, *records = [read(self.root / path) for path in result["verifications"]]
        self.assertEqual(installed["evidence_level"], "locally-installed")
        self.assertIsNone(installed["raw_log"])
        for record in [installed, *records]:
            self.assertEqual(record["details"]["editor_variant"], "mono")
            self.assertEqual(record["details"]["export_templates"], ENGINE)
        self.assertEqual([r["details"]["identity"] for r in records
                          if r["details"]["artifact"] == "package.pck"],
                         ["case-A", "case-B", "case-sample"])

    def test_UAC_14b_swapped_pack_fails_without_masking_exe_result(self):
        self.wrong_pack = True
        with self.assertRaisesRegex(ValueError, "export verification failed"):
            exports.verify_exports(self.root, None)
        records = [read(f) for f in self.root.rglob("VR-*.json")]
        self.assertEqual([r["details"]["artifact"] for r in records if r["result"] == "fail"],
                         ["package.pck"])
        self.assertEqual(sum(r["details"].get("artifact") == "game.exe" for r in records), 3)

    def test_UAC_15_only_preset_and_separate_launch_logs(self):
        result = exports.verify_exports(self.root, None)
        sample = self.run_dir / "sample"
        self.assertEqual({p.name for p in sample.iterdir()},
                         {*exports.SAMPLE, "artifacts", "export_presets.cfg"})
        self.assertEqual((sample / "export_presets.cfg").read_bytes(),
                         (self.run_dir / "A/export_presets.cfg").read_bytes())
        records = [read(self.root / path) for path in result["verifications"]]
        adopted = [r for r in records if r["details"].get("check") == "UAC-15"]
        self.assertEqual({r["details"]["artifact"] for r in adopted},
                         {"package.pck", "game.pck", "game.exe"})
        self.assertEqual(len({r["raw_log"] for r in adopted}), 3)
        for record in adopted:
            self.assertEqual(record["details"]["original_sha256"], exports.original_hashes(sample))

    def test_UAC_15_changed_user_scene_fails(self):
        def mutate(engine, cwd, log, *args):
            if "--export-release" in args and cwd.name == "sample":
                (cwd / "original.tscn").write_bytes(b"unexpected")
            return self.fake_engine(engine, cwd, log, *args)

        with patch.object(exports, "run_engine", mutate), self.assertRaisesRegex(
                ValueError, "export preparation failed"):
            exports.verify_exports(self.root, None)
        self.assertEqual((self.run_dir / "build-failure.log").read_text(encoding="utf-8"),
                         "export changed existing game")

    def test_missing_templates_do_not_record_installation(self):
        with patch.object(exports, "preflight", return_value=("engine", ENGINE, None)):
            with self.assertRaisesRegex(ValueError, "install Windows"):
                exports.verify_exports(self.root, None)
        self.assertFalse(list(self.root.rglob("VR-*.json")))

    def test_UAC_15_failed_release_still_launches_independent_pack(self):
        def failed_release(engine, cwd, log, *args):
            text = self.fake_engine(engine, cwd, log, *args)
            if cwd.name == "sample" and "--export-release" in args:
                raise ValueError("release failed")
            return text

        with patch.object(exports, "run_engine", failed_release), self.assertRaisesRegex(
                ValueError, "export verification failed"):
            exports.verify_exports(self.root, None)
        records = [read(f) for f in self.root.rglob("VR-*.json")]
        self.assertEqual(sum(r["result"] == "pass" for r in records), 8)
        self.assertEqual({r["details"]["artifact"]: r["result"] for r in records
                          if r["details"].get("check") == "UAC-15"},
                         {"package.pck": "pass", "game.pck": "fail", "game.exe": "fail"})

    def test_wrong_template_manifest_fails_before_install_record(self):
        path = self.root.parent / "Godot/export_templates" / ENGINE / "version.txt"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"4.5.1.stable")
        with self.assertRaisesRegex(ValueError, "unexpected export template version"):
            exports.verify_exports(self.root, None)
        self.assertFalse(list(self.root.rglob("VR-*.json")))

    def test_wrong_exe_runtime_fails_even_with_correct_identity(self):
        def wrong_version(engine, cwd, log, *args):
            text = self.fake_engine(engine, cwd, log, *args)
            if "--log-file" in args:
                args[2].write_bytes(text.replace(ENGINE, "4.5.1.stable").encode("utf-8"))
            return text

        with patch.object(exports, "run_engine", wrong_version), self.assertRaisesRegex(
                ValueError, "export verification failed"):
            exports.verify_exports(self.root, None)
        records = [read(f) for f in self.root.rglob("VR-*.json")]
        self.assertEqual([r["details"]["artifact"] for r in records if r["result"] == "fail"],
                         ["game.exe"] * 3)
