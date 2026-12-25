"""Administrative transition and replay tests in isolated roots, ADR-0033/34."""
import json
import os
import unittest
from unittest.mock import patch

if __package__:
    from .support import ABSENT, SAMPLE, RETIRED, TOOL, Case, cli, read, write
else:
    from support import ABSENT, SAMPLE, RETIRED, TOOL, Case, cli, read, write

from local_kb.admin_decide import decide
from local_kb.admin_snapshot import ActivationPending, snapshot, snapshot_lock, validate_root
from local_kb.catalog import load_catalog, snapshot_id

DAY = "2026-12-12"


class DecisionTests(Case):
    def invoke(self, target="retired", *, ref=SAMPLE, source="candidate", day=DAY,
               decider="Fixture admin", reason="Retest", version="2", succeeds=True):
        result = cli("decide", ref, "--from-status", source, "--to-status", target,
                     "--date", day, "--decider", decider, "--reason", reason,
                     "--catalog-version", version, root=self.root, script="local_kb_admin.py")
        self.assertEqual(result.returncode, 0 if succeeds else 1, result.stderr)
        if succeeds:
            self.assertFalse(result.stderr)
            return json.loads(result.stdout)
        self.assertFalse(result.stdout)
        return result.stderr

    def query(self, *args):
        result = cli("query", "--kind", "capability", "--text", SAMPLE.split("@")[0],
                     *args, root=self.root)
        self.assertEqual(result.returncode, 0)
        return result.stdout

    def test_uac_19_publish_and_retire_on_cli(self):
        initial = snapshot(self.root, "1")["snapshot_id"]
        original = self.source().read_bytes()
        first = self.invoke("published")
        pin = first["pointer"]["snapshot_id"]
        self.assertNotEqual(initial, pin)
        self.assertEqual(first["decision"], "decisions/DR-0002.json")
        self.assertEqual(read(self.root / first["decision"]), dict(
            schema="local-kb.decision.v1", ref=SAMPLE, from_status="candidate",
            to_status="published", decider="Fixture admin", reason="Retest", date=DAY))
        self.assertEqual(first["pointer"], read(self.pointer))
        query = self.query()
        self.assertEqual(json.loads(query)["status"], "hit")
        published = json.loads(query)["candidates"][0]
        self.assertEqual((published["ref"], published["lifecycle"]), (SAMPLE, "published"))
        second = self.invoke(source="published")
        self.assertEqual(second["decision"], "decisions/DR-0003.json")
        self.assertEqual(second["pointer"], read(self.pointer))
        self.assertEqual(json.loads(self.query("--snapshot", pin))["candidates"],
                         json.loads(query)["candidates"])
        after = self.query()
        self.assertEqual(after, self.query())
        self.assertEqual(json.loads(after)["status"], "zero_hit")
        opened = cli("open", SAMPLE, root=self.root)
        self.assertEqual(opened.returncode, 0)
        self.assertEqual(opened.stdout, cli("open", SAMPLE, root=self.root).stdout)
        self.assertNotIn(SAMPLE, [r["ref"] for r in json.loads(after)["candidates"]])
        self.assertIn(SAMPLE, [r["ref"] for r in json.loads(self.query("--include-retired"))["candidates"]])
        current = self.expect("ok", SAMPLE, root=self.root)["entry"]
        self.assertTrue(current["retired"])
        self.assertEqual(current["lifecycle"], "retired")
        self.assertEqual(self.source().read_bytes(), original)
        for old, status in [(initial, "candidate"), (pin, "published")]:
            row = self.expect("ok", SAMPLE, "--snapshot", old, root=self.root)["entry"]
            self.assertEqual(row["lifecycle"], status)
            self.assertEqual(row["files"], current["files"])
            self.assertEqual(row["entry_sha256"], current["entry_sha256"])

    def test_uac_19_invalid_transition_or_record_leaves_no_change(self):
        before = snapshot(self.root, "1")
        for opts in [dict(target="candidate"), dict(target="published", ref=ABSENT),
                     dict(target="published", source="retired", ref=RETIRED),
                     dict(ref="ui.score_display@0.1.0"), dict(source="published"),
                     dict(reason="  "), dict(decider=" "), dict(day="2026-01-01"),
                     dict(day="2026-02-31"), dict(version=""), dict(version="v\ufffd")]:
            with self.subTest(opts=opts):
                self.invoke(succeeds=False, **opts)
                self.assertEqual(list(self.decision.parent.iterdir()), [self.decision])
                self.assertEqual(read(self.pointer), before)
        self.source().with_name("body.md").write_bytes(b"changed")
        self.assertIn(b"new version", self.invoke(succeeds=False))

    def test_decision_history_rejects_backfill_and_forgery(self):
        self.decision.rename(self.decision.with_name("DR-9999.json"))
        snapshot(self.root, "1")
        write(self.decision, dict(read(self.decision.with_name("DR-9999.json")), ref=SAMPLE))
        with self.assertRaisesRegex(ValueError, "out-of-order"):
            validate_root(self.root)
        self.decision.unlink()
        self.assertEqual(self.invoke()["decision"], "decisions/DR-10000.json")
        fake = load_catalog(self.root)
        fake["decisions"].pop("decisions/DR-10000.json")
        pin = fake["snapshot_id"] = snapshot_id(fake)
        write(self.snaps / pin / "catalog.json", fake)
        index = read(self.snaps / "index.json")
        write(self.snaps / "index.json", [index[0], pin, index[1]])
        with self.assertRaisesRegex(ValueError, "not backed by a decision"):
            validate_root(self.root)

    def test_contention_and_pointer_failure_allow_same_retry(self):
        old = snapshot(self.root, "1")
        index = self.snaps / "index.json"
        index.write_bytes(json.dumps(read(index)).encode("utf-8") + b"\r\n")
        before = index.read_bytes()
        with snapshot_lock(self.root):
            self.assertIn(b"already in progress", self.invoke(succeeds=False))
        replace = os.replace

        def lock_pointer(src, dst):
            if dst == self.pointer:
                self.assertEqual(load_catalog(self.root)["snapshot_id"], old["snapshot_id"])
                raise PermissionError("busy")
            replace(src, dst)

        with patch("local_kb.admin_snapshot.os.replace", lock_pointer):
            with self.assertRaises(PermissionError):
                decide(self.root, SAMPLE, "candidate", "retired", "Fixture admin", DAY, "Retest", "2")
        self.assertEqual(index.read_bytes(), before)
        self.assertEqual(read(self.pointer), old)
        self.assertEqual(list(self.decision.parent.iterdir()), [self.decision])
        validate_root(self.root)
        self.assertEqual(self.invoke()["decision"], "decisions/DR-0002.json")

    def test_both_pointer_and_rollback_locked_keep_ledger_recoverable(self):
        old = snapshot(self.root, "1")
        replace = os.replace
        ledger = self.snaps / "index.json"

        def lock_both(src, dst):
            if dst == self.pointer or (dst == ledger and len(read(ledger)) > 1):
                raise PermissionError("busy")
            replace(src, dst)

        with patch("local_kb.admin_snapshot.os.replace", lock_both):
            with self.assertRaisesRegex(ActivationPending, "retry snapshot"):
                decide(self.root, SAMPLE, "candidate", "retired", "Fixture admin", DAY, "Retest", "2")
        self.assertEqual(read(self.pointer), old)
        validate_root(self.root)
        registered = read(ledger)
        self.assertEqual(snapshot(self.root, "2")["snapshot_id"], registered[-1])
        self.assertEqual(read(ledger), registered)
        self.assertTrue(self.expect("ok", SAMPLE, root=self.root)["entry"]["retired"])

    def test_interrupted_validation_and_index_replacement_preserve_old_pin(self):
        old = snapshot(self.root, "1")
        replace = os.replace

        def interrupt_after_replace(src, dst):
            replace(src, dst)
            if dst.name == "index.json" and len(read(dst)) == 2:
                raise KeyboardInterrupt

        for failure in [patch("local_kb.admin_snapshot.validate_root", side_effect=KeyboardInterrupt),
                        patch("local_kb.admin_snapshot.os.replace", interrupt_after_replace)]:
            with failure, self.assertRaises(KeyboardInterrupt):
                decide(self.root, SAMPLE, "candidate", "retired", "Fixture admin", DAY, "Retest", "2")
            self.assertEqual(list(self.decision.parent.iterdir()), [self.decision])
            self.assertEqual(snapshot(self.root, "1"), old)

    def test_first_delivery_has_no_published_decisions(self):
        root = TOOL.parent
        validate_root(root)
        catalog = load_catalog(root, "kbs-5b1d01428c2e4b35")
        self.assertTrue(catalog["entries"])
        for row in catalog["entries"]:
            self.assertEqual(row["lifecycle"], "candidate")
        for path in catalog["decisions"]:
            self.assertNotEqual(read(root / path).get("to_status"), "published")


if __name__ == "__main__":
    unittest.main()
