"""Portable Local 01 / 02 CLI contracts, ADR-0033 and ADR-0034."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import FIXTURE, FIXTURES, TOOL, canonical, cli, read, validate
else:
    from support import FIXTURE, FIXTURES, TOOL, canonical, cli, read, validate


def inventory(root):
    return {p: p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


class SharedContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = read(FIXTURE / "cases.json")
        cls.cases = cls.manifest["cases"]

    def test_consumer_v1_frozen_inputs_and_results(self):
        """ADR-0033, ADR-0037. Detect coordinated changes to reader and goldens."""
        lock = FIXTURES / "contract-l01.v1.lock.json"
        self.assertEqual(sha256(lock.read_bytes()).hexdigest(),
                         "0a8003df13e089381087f655c2a57be3d9a0b146b1f8b4f8d816e223a29df093")
        self.assertEqual(len(self.cases), 18)
        inputs = [TOOL.parent / "contracts" / f"local-kb-{name}.v1.schema.json"
                  for name in ("request", "result")]
        inputs.extend(p for p in FIXTURE.rglob("*") if p.is_file())
        actual = {p.relative_to(TOOL.parent).as_posix(): sha256(p.read_bytes()).hexdigest()
                  for p in inputs}
        self.maxDiff = None
        self.assertEqual(actual, read(lock))

    def test_uac_04_shared_contract_coverage(self):
        schema = read(TOOL.parent / "contracts/local-kb-result.v1.schema.json")
        statuses = schema["properties"]["status"]["enum"]
        self.assertEqual(len(statuses), 10)
        self.assertEqual({case["status"] for case in self.cases}, set(statuses))
        self.assertEqual(len({case["name"] for case in self.cases}), len(self.cases))
        hit = read(FIXTURE / "expected/hit.json")["candidates"][0]
        self.assertEqual(hit["provenance"]["source"], "\u79bb\u7ebf\u6837\u4f8b")
        self.assertEqual(hit["license"]["license"], "CC0-1.0")
        self.assertTrue(read(FIXTURE / "expected/multiple.json")["truncated"])
        self.assertEqual(read(FIXTURE / "expected/retired.json")["entry"]["lifecycle"], "retired")
        self.assertEqual(read(FIXTURE / "expected/corrupt.json")["reason"], "snapshot_corrupt")
        self.assertEqual(self.manifest["snapshot_id"],
                         read(FIXTURE / "snapshots/current.json")["snapshot_id"])

    def test_uac_04_reader_and_windows_wrapper(self):
        game = FIXTURES / "game-project"
        before = inventory(game)
        for case in self.cases:
            with self.subTest(case=case["name"]), TemporaryDirectory() as directory:
                self.check_case(case, Path(directory), game)
        self.assertEqual(before, inventory(game))

    def check_case(self, case, temp, game):
        expected = (FIXTURE / case["expected"]).read_bytes()
        obj = json.loads(expected.decode("utf-8"))
        validate(obj, "result")
        self.assertEqual(canonical(obj), expected)
        self.assertEqual(obj["status"], case["status"])
        root = FIXTURES / case["root"]
        if case["root"] == "corrupt":
            root = temp / "corrupt"
            catalog = root / "snapshots" / self.manifest["snapshot_id"] / "catalog.json"
            catalog.parent.mkdir(parents=True)
            pointer = "snapshots/current.json"
            (root / pointer).write_bytes((FIXTURE / pointer).read_bytes())
            catalog.write_bytes(b"{")
        stdin = case.get("stdin", "").encode("utf-8")
        for use_cmd in ([False, True] if os.name == "nt" else [False]):
            args = list(case["args"])
            log = temp / ("cmd.json" if use_cmd else "python.json")
            if case.get("external_log"):
                args.extend(["--log", str(log)])
            with self.subTest(cmd=use_cmd):
                if use_cmd:
                    proc = subprocess.run([str(TOOL / "local-kb.cmd"), *args, "--kb-root", str(root)],
                                          cwd=game, input=stdin, capture_output=True, timeout=20)
                else:
                    proc = cli(*args, root=root, cwd=game, stdin=stdin)
                self.assertEqual(proc.returncode, case["code"], proc.stderr)
                self.assertEqual(proc.stdout, expected)
                self.assertFalse(proc.stderr)
                if case.get("external_log"):
                    self.assertEqual(log.read_bytes(), expected)

    def test_uac_04_replay_fixed_snapshot_100_times(self):
        case = next(c for c in self.cases if c["name"] == "pinned")
        self.assertEqual(case["args"][-2:], ["--snapshot", self.manifest["snapshot_id"]])
        expected = (FIXTURE / case["expected"]).read_bytes()
        for _ in range(100):
            proc = cli(*case["args"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse(proc.stderr)
            self.assertEqual(proc.stdout, expected)


if __name__ == "__main__":
    unittest.main()
