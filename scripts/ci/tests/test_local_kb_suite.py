"""Run isolated tool tests via the existing CI discovery gate (ADR-0034)."""
from pathlib import Path
import subprocess
import sys
import unittest


class LocalKbSuite(unittest.TestCase):
    def test_tool_suite(self):
        root = Path(__file__).resolve().parents[3]
        process = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "kb/tool/tests", "-t", "kb/tool"],
            cwd=root, capture_output=True,
        )
        output = (process.stdout + process.stderr).decode("utf-8", errors="replace")
        self.assertEqual(process.returncode, 0, output)
        self.assertRegex(output, r"Ran [1-9][0-9]* tests?\b", output)


if __name__ == "__main__":
    unittest.main()
