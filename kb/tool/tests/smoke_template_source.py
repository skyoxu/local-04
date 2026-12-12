"""Windows UAC-14a runtime check (ADR-0035). Run directly with GODOT_BIN set."""
import os
from pathlib import Path
import shutil
import subprocess
import unittest
import uuid

from test_template_source import ROOT, SOURCE, TemplateSourceTests


class WindowsTemplateSmoke(unittest.TestCase):
    def test_uac_14a_press_release_click_and_negative_control(self):
        engine = Path(os.environ["GODOT_BIN"]).resolve(strict=True)
        version = subprocess.check_output([engine, "--version"], timeout=20).decode().strip()
        self.assertTrue(version.startswith("4.5.1.stable.mono."), version)
        identity = "local04-smoke-" + uuid.uuid4().hex[:12]
        evidence = ROOT / "logs/kb/verify" / identity
        project = evidence / "project"
        userdata = Path(os.environ["APPDATA"]) / identity
        self.assertFalse(userdata.exists())
        evidence.mkdir(parents=True)
        print(version, evidence.relative_to(ROOT))
        shutil.copytree(SOURCE, project, ignore=shutil.ignore_patterns(".godot", "artifacts", "__pycache__"))
        config = project / "project.godot"
        original = config.read_text(encoding="utf-8")
        self.assertEqual(original.count('config/name="Local Game"'), 1)
        custom = (f'config/name="{identity}"\nconfig/use_custom_user_dir=true\n'
                  f'config/custom_user_dir_name="{identity}"')
        config.write_text(original.replace('config/name="Local Game"', custom),
                          encoding="utf-8", newline="\n")

        def run(tag, *args, expected=0):
            result = subprocess.run([engine, "--headless", *args], cwd=project, timeout=90,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            (evidence / f"{tag}.log").write_bytes(result.stdout)
            text = result.stdout.decode("utf-8", errors="replace")
            self.assertEqual(result.returncode, expected, text)
            return text

        run("import", "--import")
        self.assertIn("[bootstrap] ready", run("startup", "--quit-after", "3"))
        smoke = ("--script", "res://qa/smoke.gd")
        self.assertIn("[smoke] passed", run("smoke", *smoke))
        logfile = shutil.copyfile(userdata / "logs/godot.log", evidence / "user.log")
        lines = logfile.read_text(encoding="utf-8").splitlines()
        self.assertIn("[bootstrap] ready", lines)
        self.assertIn("[smoke] passed", lines)
        self.assertEqual([line for line in lines if line.startswith("[input]")],
                         ["[input] project_confirm total=1", "[input] project_confirm total=2"])

        script = project / "scripts/main.gd"
        source = script.read_text(encoding="utf-8")
        self.assertEqual(source.count("event.is_action_pressed"), 1)
        script.write_text(source.replace("event.is_action_pressed", "event.is_action_released"),
                          encoding="utf-8", newline="\n")
        self.assertIn("Space press must update count, UI and signal immediately",
                      run("negative", *smoke, expected=1))


if __name__ == "__main__":
    # Stop before running the engine if the pinned source tests fail.
    unittest.main(verbosity=2, failfast=True)
