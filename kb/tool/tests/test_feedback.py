"""Result cue provenance, isolation and evidence (ADR-0033 and ADR-0035)."""
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

if __package__:
    from .support import TOOL, cli, digest, parse, read
else:
    from support import TOOL, cli, digest, parse, read

from local_kb.admin_feedback import check_host, verify_feedback
from local_kb.kinds.module import PULSE, PULSE_HOST, validate

ROOT = TOOL.parent
SOURCE = ROOT / "entries/module/ui.result_pulse/0.1.0"
PROOF = ROOT / "verifications/module/ui.result_pulse/0.1.0"


class FeedbackTests(unittest.TestCase):
    def test_uac_12_open_feedback(self):
        result = cli("open", PULSE, root=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        entry = parse(result.stdout)["entry"]
        self.assertEqual(entry["details"]["host_path"], PULSE_HOST)
        self.assertIn("REJECTED", entry["details"]["feedback"]["muted"])
        self.assertNotIn("visual_status", entry)
        for key in ("card_path", "check_path", "scene_path", "host_path"):
            path = SOURCE / entry["details"][key]
            self.assertEqual(entry["files"][path.relative_to(ROOT).as_posix()], digest(path.read_bytes()))

    def test_uac_12_reject_incomplete_module(self):
        entry = read(SOURCE / "entry.json")
        validate(entry)
        for item in entry["files"]:
            with self.subTest(path=item["path"]), self.assertRaisesRegex(ValueError, "files"):
                validate(dict(entry, files=[f for f in entry["files"] if f != item]))
        with self.assertRaisesRegex(ValueError, "source"):
            validate(dict(entry, provenance=dict(entry["provenance"], revision="main")))

    def test_uac_12_real_windows_feedback_runs(self):
        records = [read(p) for p in PROOF.glob("VR-*.json")]
        for mode in ("headless", "visual-capture"):
            row = next(r for r in records if r["run_mode"] == mode and r["result"] == "pass"
                       and r["evidence_level"] == "repo-verified")
            self.assertTrue(row["engine_version"].startswith("4.5.1.stable.mono."))
            self.assertEqual(row["os"], "Windows")
            details = row["details"]
            self.assertEqual(details["entry_sha256"], digest((SOURCE / "entry.json").read_bytes()))
            self.assertEqual(details["samples_ms"], [120, 120, 460, 120])
            self.assertEqual(details["gameplay_changes"], 0)
            for field in ("paused", "resumed", "rewound", "muted", "released", "mouse_passthrough", "independent_import"):
                self.assertIs(details[field], True)
            if mode == "headless":
                self.assertFalse(row["attachments"])
            else:
                self.assertEqual(details["state"], "REJECTED")
                self.assertEqual(details["elapsed_ms"], 120)
                image, = row["attachments"]
                self.assertEqual(digest((PROOF / image["path"]).read_bytes()), image["sha256"])

    def test_missing_checks_and_capture_are_failures(self):
        with patch("local_kb.admin_feedback.execute", return_value="") as run:
            with self.assertRaisesRegex(ValueError, "incomplete"):
                check_host(None, None, Path("test.log"), False)
            run.return_value = "[pulse] passed: repeat rewind pause mute isolation input teardown"
            with self.assertRaisesRegex(ValueError, "marker"):
                check_host(None, None, Path("test.log"), True)

    def test_failed_capture_has_no_headless_claims(self):
        with TemporaryDirectory() as temp, ExitStack() as stack:
            def fake(name, **opts):
                return stack.enter_context(patch("local_kb.admin_feedback." + name, **opts))

            run = Path(temp) / "logs"
            run.mkdir()
            fake("ROOT", new=Path(temp) / "kb")
            fake("run_directory", return_value=run)
            fake("preflight", return_value=(None, "4.5.1", None))
            for name in ("independent_import", "extract_template", "isolate", "copy_package", "execute"):
                fake(name)
            fake("check_host", side_effect=[None, ValueError("graphical startup failed")])
            append = fake("append_record", return_value="record.json")
            with self.assertRaisesRegex(ValueError, "graphical startup failed"):
                verify_feedback(ROOT, None, True)
            good, failure = [call.args[2] for call in append.call_args_list]
            self.assertEqual((good["run_mode"], good["result"]), ("headless", "pass"))
            self.assertTrue(good["details"]["resumed"])
            self.assertEqual((failure["run_mode"], failure["result"]), ("visual-capture", "fail"))
            for key in ("paused", "resumed", "rewound", "muted", "released", "gameplay_changes"):
                self.assertNotIn(key, failure["details"])
