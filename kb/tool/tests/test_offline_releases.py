"""Published files and maintenance paths must survive log cleanup. ADR-0035/0039/0045."""
import ast
from hashlib import sha256
import json
import runpy
import subprocess
import sys
from pathlib import Path
import unittest

KB = Path(__file__).resolve().parents[2]
RELEASES = KB / "releases"


class OfflineReleaseTests(unittest.TestCase):
    def test_verify_registers_and_runs_both_modes(self):
        entry = RELEASES / "verify.py"
        manifest = json.loads((RELEASES / "manifest.json").read_bytes())
        registration = runpy.run_path(str(entry))
        self.assertEqual(set(manifest), {f"{v}/{m}" for v in registration["VERSIONS"]
                                         for m in registration["MODES"]})
        for version in ("v2.9", "v2.10", "v2.11", "v2.12", "v2.13", "v2.14"):
            result = subprocess.check_output([sys.executable, "-B", str(entry), version, "both"],
                                             timeout=240, text=True)
            observed = [line for line in result.splitlines() if line.startswith("Verified ")]
            self.assertCountEqual(observed, [f"Verified {k} {p['snapshot_id']}" for k, p in manifest.items()
                                             if k.startswith(version + "/")])

    def test_manifest_is_complete_and_pinned(self):
        manifest = json.loads((RELEASES / "manifest.json").read_bytes())
        versions = ["gdd-v1", "v2.0/sample", "v2.0/catalog", "v2.0/full"]
        versions.extend(f"v2.{n}" for n in range(1, 15))
        self.assertEqual(set(manifest), {v + "/" + m for v in versions for m in ("author", "evaluation")})
        for filename in ("bundle.zip", "receipt.json"):
            self.assertEqual(set(manifest), {p.parent.relative_to(RELEASES).as_posix()
                                             for p in RELEASES.rglob(filename)})
        for name, pin in manifest.items():
            with self.subTest(name=name):
                folder = RELEASES / name
                receipt = (folder / "receipt.json").read_bytes()
                self.assertEqual(sha256(receipt).hexdigest(), pin["receipt_sha256"])
                meta = json.loads(receipt)
                self.assertEqual(meta["mode"], folder.name)
                self.assertEqual(meta["snapshot_id"], pin["snapshot_id"])
                self.assertEqual(meta["zip_sha256"], pin["zip_sha256"])
                self.assertEqual(sha256((folder / "bundle.zip").read_bytes()).hexdigest(), pin["zip_sha256"])

    def test_full_source_exclusion_policy(self):
        policy = (RELEASES / "v2.0/policy.json").read_bytes()
        self.assertEqual(sha256(policy).hexdigest(),
                         "61f93ed22c38c88c9a4d5550c20063db490de4523304a7fc4a5bd39af88504b0")
        self.assertEqual(json.loads(policy)["sources"], ["a2z"])
        original = (KB / "gdd/frozen/exclude-a2z.json").read_bytes()
        self.assertEqual(json.loads(original), json.loads(policy))
        self.assertEqual(sha256(original).hexdigest(),
                         "b4d40655cf1b6e93779a30be401d28aed7f18f5e67ad01d4dd67e331ab5e6096")

    def test_no_log_paths_in_release_or_build_tools(self):
        for folder in (RELEASES, KB / "gdd", KB / "capabilities"):
            for script in folder.rglob("*.py"):
                tree = ast.parse(script.read_bytes())
                for node in ast.walk(tree):
                    if isinstance(node, ast.Constant) and isinstance(node.value, str):
                        self.assertNotIn("logs", node.value.lower().replace(chr(92), "/").split("/"),
                                         f"{script.name}:{node.lineno}")
