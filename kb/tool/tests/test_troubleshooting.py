"""UAC-13 symptom lookup against real CLI and private offline catalogs, ADR-0033/34."""
from copy import deepcopy
import json
import shutil
from tempfile import TemporaryDirectory
import unittest
from pathlib import Path

if __package__:
    from .support import TOOL, cli, read, write
else:
    from support import TOOL, cli, read, write

from local_kb.admin_snapshot import snapshot
from local_kb.kinds.troubleshooting import validate

ROOT = TOOL.parent
CARDS = ROOT / "entries/troubleshooting"
SYMPTOM = "\u9ad8\u901f\u7a7f\u5899"
PIN = "33e08e14c517541fac3d9069e82fb3ee2fc99a10"


class TroubleshootingTests(unittest.TestCase):
    def lookup(self, *args, root=ROOT, code=0):
        call = cli(*args, root=root, script="lookup_debug.py")
        self.assertEqual(call.returncode, code, call.stderr)
        self.assertFalse(call.stderr)
        return json.loads(call.stdout.decode("utf-8"))

    def test_uac_13_official_hit_matches_canonical_cli_and_log(self):
        pin = read(ROOT / "snapshots/current.json")["snapshot_id"]
        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "external.json"
            query = cli("query", "--kind", "troubleshooting", "--text", SYMPTOM, "--snapshot", pin,
                        root=ROOT)
            result = self.lookup("--snapshot", pin, SYMPTOM, "--log", str(log))
            self.assertEqual(query.returncode, 0)
            self.assertEqual(log.read_bytes(), query.stdout)
            self.assertEqual(result, json.loads(query.stdout))
        self.assertEqual(result["status"], "hit")
        item, = result["candidates"]
        self.assertEqual(item["ref"], "physics.fast-body@0.1.0")
        self.assertEqual(item["provenance"]["revision"], PIN)
        self.assertEqual(item["provenance"]["path"], "tutorials/physics/troubleshooting_physics_issues.rst")
        self.assertIn("\u8fde\u7eed\u78b0\u649e\u68c0\u6d4b", item["details"]["check"])
        self.assertIn("\u76f8\u540c\u901f\u5ea6", item["details"]["project_recheck"])

    def test_uac_13_unknown_counts_only_searched_entries(self):
        result = self.lookup("zzzzunregistered")
        self.assertEqual(result["status"], "zero_hit")
        self.assertEqual(result["searched_count"], 5)
        self.assertEqual(result["catalog_version"], read(ROOT / "snapshots/current.json")["catalog_version"])
        filtered = self.lookup(SYMPTOM, "--filter", "godot_version=3.0")
        self.assertEqual(filtered["status"], "zero_hit")
        self.assertEqual(filtered["searched_count"], 0)
        self.assertEqual(filtered["searched_scope"]["filters"], {"godot_version": ["3.0"]})

    def test_uac_13_scope_hides_count_and_matches(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "isolated"
            shutil.copytree(CARDS, root / "entries/troubleshooting")
            write(root / "visibility_scopes.json", ["public", "private", "empty"])
            row = root / "entries/troubleshooting/physics.fast-body/0.1.0/entry.json"
            write(row, dict(read(row), visibility=["private"]))
            snapshot(root, "1")
            public = self.lookup(SYMPTOM, root=root)
            self.assertEqual((public["status"], public["searched_count"]), ("zero_hit", 4))
            result = self.lookup(SYMPTOM, "--scope", "empty", root=root)
            self.assertEqual(result["status"], "zero_hit")
            self.assertEqual(result["candidates"], [])
            self.assertNotIn("searched_count", result)
            self.assertNotIn("physics.fast-body", json.dumps(result))

    def test_alias_cannot_switch_kind_or_discard_symptom(self):
        for args, reason in [((), "target_empty"), ((" ",), "target_empty"),
                             (("--kind", "tool", SYMPTOM), "kind_override"),
                             ((SYMPTOM, "--kind=troubleshooting"), "kind_override"),
                             ((SYMPTOM, "--text", "other"), "request_conflict")]:
            with self.subTest(args=args):
                bad = self.lookup(*args, code=2)
                self.assertEqual((bad["status"], bad["reason"]), ("invalid_request", reason))

    def test_all_five_documents_pinned_with_attribution_and_retest(self):
        stats = cli("stats", root=ROOT, script="local_kb_admin.py")
        self.assertEqual(stats.returncode, 0, stats.stderr)
        counts = json.loads(stats.stdout)["counts"]
        self.assertEqual((counts["tool"], counts["troubleshooting"]), (5, 5))
        for path in CARDS.rglob("entry.json"):
            entry = read(path)
            validate(entry)
            self.assertEqual(entry["provenance"]["revision"], PIN)
            self.assertEqual(entry["license"]["license"], "CC BY 3.0")
            self.assertIn("Godot contributors", entry["license"]["attribution"])
            body = path.with_name("body.md").read_text(encoding="utf-8")
            for key in ("symptom", "applicable", "check", "project_recheck"):
                self.assertIn(entry["details"][key], body)
                bad = deepcopy(entry)
                bad["details"][key] = " "
                with self.assertRaises(ValueError):
                    validate(bad)
            with self.assertRaises(ValueError):
                validate(dict(entry, aliases=[]))
            for key, value in [("revision", "master"), ("url", "https://example.org")]:
                with self.assertRaises(ValueError):
                    validate(dict(entry, provenance=dict(entry["provenance"], **{key: value})))
