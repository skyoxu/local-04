"""H2 consumer inputs through stdout only, ADR-0033 and ADR-0034."""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import FIXTURES, cli, read, validate
else:
    from support import FIXTURES, cli, read, validate


ROOT = FIXTURES / "h2-l02"
KIND = "mechanic-skeleton"
CARD = "h2.card@0.1.0"
GRID = "h2.grid@0.1.0"
OLD = "h2.old@0.1.0"
EXIT = {"ok": 0, "multiple": 0, "zero_hit": 0, "snapshot_missing": 3,
        "no_catalog": 3, "id_missing": 4, "version_missing": 4, "unavailable": 4}


class H2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cases = read(ROOT / "cases.json")["cases"]
        cls.cases = {row["id"]: row for row in cases}
        if len(cases) != len(cls.cases):
            raise AssertionError("duplicate case id")
        cls.pin = read(ROOT / "snapshots/current.json")["snapshot_id"]

    def call(self, *args, expected, root=ROOT):
        result = cli(*args, root=root)
        self.assertEqual(result.returncode, EXIT[expected], result.stderr)
        self.assertFalse(result.stderr)
        data = json.loads(result.stdout.decode("utf-8"))
        validate(data, "result")
        self.assertEqual(data["status"], expected)
        self.assertNotIn("h1", data["request"])
        self.assertNotIn("local02_expected", data)
        return data

    def test_uac_05_replay_pinned_probes(self):
        for key, case in self.cases.items():
            with self.subTest(case=key):
                self.assertTrue(case["probes"])
                opened = {}
                for probe in case["probes"]:
                    args = probe["args"]
                    target = FIXTURES / case["root"]
                    result = self.call(*args, expected=probe["status"], root=target)
                    self.assertEqual(result["request"].get("snapshot"), case["snapshot_id"])
                    if probe["status"] in ("no_catalog", "snapshot_missing"):
                        self.assertIsNone(result["snapshot_id"])
                    else:
                        self.assertEqual(result["snapshot_id"], self.pin)
                    entry = result.get("entry", {})
                    self.assertEqual(entry.get("lifecycle"), probe["lifecycle"])
                    hits = result.get("candidates", [])
                    self.assertEqual([row["ref"] for row in hits], probe["refs"])
                    if args[0] == "open":
                        opened[args[1]] = entry
                        if entry:
                            self.assertEqual(entry["ref"], args[1])
                            self.assertEqual(entry["kind"], KIND)
                            self.assertEqual(entry["retired"], key == "retired")
                    if key == "tie":
                        self.check_tie(hits)
                self.assertEqual(set(opened), set(case["main"] + case["secondary"]))
                if key in ("conflict", "many_secondary"):
                    scopes = {(e["details"]["scope"], e["details"]["state_owner"])
                              for e in opened.values()}
                    self.assertEqual(len(scopes), 1 if key == "conflict" else 3)

    def check_tie(self, hits):
        self.assertEqual([hit["ref"] for hit in hits], [CARD, GRID])
        self.assertEqual(hits[0]["score"], hits[1]["score"])
        for hit in hits:
            self.assertEqual(hit["lifecycle"], "published")
            self.assertTrue({"\u56de\u5408", "\u79fb\u52a8"} <= set(hit["matched_tokens"]))
            self.assertTrue(hit["details"]["progress_condition"])
        self.assertNotEqual(hits[0]["details"]["progress_condition"],
                            hits[1]["details"]["progress_condition"])

    def test_uac_05_consumer_examples(self):
        outcomes = {"one_main": "confirm", "many_secondary": "confirm", "retired": "reopen_only"}
        drafts = {"no_main", "many_main", "tie", "temporary", "unresolved", "snapshot_missing",
                  "zero_hit", "duplicate_role", "duplicate_secondary", "conflict", "unknown_id",
                  "no_catalog"}
        self.assertEqual({key: row["local02_expected"] for key, row in self.cases.items()},
                         {**outcomes, **dict.fromkeys(drafts, "draft")})
        examples = self.cases
        self.assertEqual(examples["one_main"]["main"], [CARD])
        self.assertEqual(examples["one_main"]["secondary"], [])
        self.assertEqual(examples["many_secondary"]["main"], [GRID])
        self.assertEqual(len(examples["many_secondary"]["secondary"]), 2)
        self.assertEqual(examples["no_main"]["main"], [])
        self.assertEqual(examples["many_main"]["main"], [CARD, GRID])
        self.assertEqual(examples["duplicate_role"]["main"], examples["duplicate_role"]["secondary"])
        self.assertEqual(examples["duplicate_secondary"]["secondary"], [CARD, CARD])
        self.assertEqual(examples["temporary"]["probes"][0]["lifecycle"], "candidate")

    def test_uac_05_retirement_and_unavailable(self):
        query = ["query", "--kind", KIND, "--snapshot", self.pin]
        active = self.call(*query, expected="multiple")
        all_rows = self.call(*query, "--include-retired", expected="multiple")
        self.assertNotIn(OLD, [item["ref"] for item in active["candidates"]])
        self.assertIn(OLD, [item["ref"] for item in all_rows["candidates"]])
        with TemporaryDirectory() as temp:
            copy = Path(temp) / "fixtures/h2-l02"
            shutil.copytree(ROOT, copy)
            path = "entries/mechanic-skeleton/h2.grid/0.1.0/entry.json"
            (copy / path).write_bytes(b"{}")
            failed = self.call("open", GRID, "--snapshot", self.pin, root=copy,
                               expected="unavailable")
            self.assertIn({"ref": GRID, "path": path, "reason": "digest_mismatch"},
                          failed["missing"])

    def test_uac_05_every_fixture_stays_out_of_production(self):
        entries = list((ROOT / "entries").rglob("entry.json"))
        self.assertEqual(len(entries), 6)
        for path in entries:
            with self.subTest(path=path), TemporaryDirectory() as temp:
                self.assertIs(read(path)["fixture"], True)
                target = Path(temp) / path.relative_to(ROOT)
                target.parent.mkdir(parents=True)
                shutil.copyfile(path, target)
                bad = cli("validate", root=temp, script="local_kb_admin.py")
                self.assertEqual(bad.returncode, 1)
                self.assertIn(b"fixture isolation violation", bad.stderr)
        formal = self.call("query", "--kind", KIND, expected="multiple", root=FIXTURES.parent)
        self.assertTrue(all(not row["id"].startswith("h2.") for row in formal["candidates"]))
