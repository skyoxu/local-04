"""Small private trees per test, ADR-0033."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))

from local_kb.contracts import canonical, digest, parse, validate
from local_kb.reader import run

FIXTURES = TOOL.parent / "fixtures"
FIXTURE = FIXTURES / "contract-l01"
SAMPLE = "demo.sample@1.0.0"
RETIRED = "demo.retired@1.0.0"
ABSENT = "demo.absent@1.0.0"
COMPOSITE = "demo.composite@1.0.0"
PIN = "kbs-0000000000000000"


def read(path):
    return parse(path.read_bytes())


def write(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(canonical(obj))


def cli(*args, root=FIXTURE, cwd=None, stdin=None, script="local_kb.py", **env):
    cmd = [sys.executable, str(TOOL / script), *args]
    if root is not None:
        cmd.extend(["--kb-root", str(root)])
    return subprocess.run(cmd, cwd=cwd, input=stdin, env={**os.environ, **env},
                          capture_output=True, timeout=15)


class Case(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.temp = Path(tmp.name)
        self.root = self.temp / "fixtures" / "test"
        # Copy just this story's seed entries, even after the fixture grows.
        for ref in (SAMPLE, RETIRED, ABSENT, COMPOSITE):
            directory = self.source(ref).parent
            shutil.copytree(FIXTURE / directory.relative_to(self.root), directory)
        filename = "decisions/DR-0001.json"
        self.decision = self.root / filename
        write(self.decision, read(FIXTURE / filename))
        self.snaps = self.root / "snapshots"
        self.pointer = self.snaps / "current.json"

    def source(self, ref=SAMPLE):
        return self.root / "entries" / "capability" / ref.replace("@", "/") / "entry.json"

    def update(self, ref=SAMPLE, **kwargs):
        path = self.source(ref)
        write(path, dict(read(path), **kwargs))

    def expect(self, status, *args, root=FIXTURE):
        data, code = run(["open", *args, "--kb-root", str(root)])
        value = json.loads(data)
        validate(value, "result")
        self.assertEqual(value["status"], status, value)
        self.assertEqual(code, {"ok": 0, "invalid_request": 2, "snapshot_missing": 3,
                                "no_catalog": 3}.get(status, 4))
        self.assertEqual(data, canonical(value))
        return value
