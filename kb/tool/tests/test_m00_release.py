"""Frozen M00 delivery and legacy consumer pins, ADR-0033/35/36/46/47."""
from pathlib import Path
import unittest
from zipfile import ZipFile

if __package__:
    from .support import TOOL, cli, digest, read, parse
else:
    from support import TOOL, cli, digest, read, parse

from local_kb.catalog import load_catalog

KB = TOOL.parent
ROOT = KB.parent
BASELINE = ROOT / "docs/workflows/local-02-m00.json"
PIN = "kbs-f328bb9082a962b0"
GUIDE = "local04.setup_guide@0.1.0"
GDS = "local04.godot.windows-gdscript@0.1.1"
CS = "local04.godot.windows-csharp@0.1.0"


class M00Release(unittest.TestCase):
    def checked(self, item):
        path = ROOT / item["path"]
        self.assertTrue(path.resolve().is_relative_to(KB.resolve()))
        self.assertEqual(digest(path.read_bytes()), item["sha256"])
        return path

    def snapshot(self, item):
        path = self.checked(item)
        self.assertEqual(path, KB / "snapshots" / item["snapshot_id"] / "catalog.json")
        catalog = load_catalog(KB, item["snapshot_id"])
        self.assertEqual(catalog["catalog_version"], item["catalog_version"])
        return {row["ref"]: row for row in catalog["entries"]}

    def test_default_release(self):
        plan = read(BASELINE)
        for item in plan["entries"]:
            with self.subTest(ref=item["ref"]):
                r = cli("open", item["ref"], root=KB)
                self.assertEqual(r.returncode, 0, r.stderr)
                opened = parse(r.stdout)
                self.assertEqual(opened["status"], "ok")
                self.assertEqual(opened["entry"]["lifecycle"], "published")
                self.assertEqual(opened["entry"]["entry_sha256"], item["entry"]["sha256"])

    def test_release_scope_and_legacy_versions(self):
        plan = read(BASELINE)
        self.assertEqual(plan["snapshot"]["snapshot_id"], PIN)
        current = self.snapshot(plan["snapshot"])
        expected = {GUIDE, GDS, CS}
        self.assertEqual(len(plan["entries"]), 3)
        self.assertEqual({e["ref"] for e in plan["entries"]}, expected)
        previous = load_catalog(KB, "kbs-5b1d01428c2e4b35")
        self.assertEqual(set(current), {r["ref"] for r in previous["entries"]})
        for row in previous["entries"]:
            want = dict(row, lifecycle="published") if row["ref"] in expected else row
            self.assertEqual(current[row["ref"]], want)
        for item in plan["entries"]:
            ref = item["ref"]
            pin = "kbs-5b1d01428c2e4b35" if ref == CS else "kbs-07b076cddbbd05bd"
            self.assertEqual(item["consumer_snapshot"]["snapshot_id"], pin)
            prior = self.snapshot(item["consumer_snapshot"])[ref]
            self.assertEqual(prior["lifecycle"], "candidate")
            self.assertEqual(prior["entry_sha256"], current[ref]["entry_sha256"])
            self.assertEqual(item["entry"]["sha256"], current[ref]["entry_sha256"])
            self.checked(item["entry"])
            self.assertEqual(item["license"], prior["license"])
            self.assertEqual(item["source"], prior["provenance"])
            decision = read(self.checked(item["decision"]))
            self.assertEqual((decision["ref"], decision["from_status"], decision["to_status"]),
                             (ref, "candidate", "published"))
            for key in (["body"] if ref == GUIDE else ["original", "distribution"]):
                path = self.checked(item[key]).relative_to(KB).as_posix()
                self.assertEqual(prior["files"][path], item[key]["sha256"])

    def test_payload_and_manifest(self):
        for item in read(BASELINE)["entries"]:
            if item["ref"] == GUIDE:
                continue
            data = {}
            for role in ("original", "distribution"):
                part = item[role]
                with ZipFile(self.checked(part)) as bundle:
                    info = parse(bundle.read("template-manifest.json"))
                    self.assertEqual(info["id"] + "@" + info["version"], item["ref"])
                    hashes = {f["path"]: f["sha256"] for f in info["files"]}
                    self.assertEqual(len(info["files"]), len(hashes))
                    self.assertEqual(len(hashes), part["payload_count"])
                    self.assertCountEqual(bundle.namelist(), [*hashes, "template-manifest.json"])
                    for name, sha in hashes.items():
                        self.assertEqual(digest(bundle.read(name)), sha)
                    data[role] = hashes
            self.assertEqual(data["original"].pop("artifacts/.gdignore"), digest(b""))
            self.assertEqual(data["original"], data["distribution"])
