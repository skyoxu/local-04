"""ADR-0033 UTF-8, replay and exit contract."""
import json
import unittest

if __package__:
    from .support import Case, SAMPLE, PIN, ABSENT, FIXTURES, FIXTURE, run, canonical, cli, validate
else:
    from support import Case, SAMPLE, PIN, ABSENT, FIXTURES, FIXTURE, run, canonical, cli, validate


class ResultTests(Case):
    def test_uac_04_first_delivery_schema_and_expanded_open(self):
        from hashlib import sha256
        root = FIXTURES.parent
        contract = root / "contracts/local-kb-result.v1.schema.json"
        self.assertEqual(sha256(contract.read_bytes()).hexdigest(),
                         "d8c560d25d668bb0aeb2f220a908dcf263aaf3cf29a9ca8f17a436ffec07f49d")
        for ref, field, value in [
                ("inventory.reject_full@0.1.0", "aliases", "\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305"),
                ("preset.card_focus@0.1.0", "pinned_dependencies", "skeleton.card_battle@0.1.0"),
                ("recipe.timer_score_display@0.1.0", "dependencies", "ui.score_display@0.1.0")]:
            opened = json.loads(cli("open", ref, root=root).stdout)
            validate(opened, "result")
            self.assertIn(value, opened["entry"]["details"][field])

    def test_canonical_cp936_and_replay(self):
        p = cli("open", SAMPLE, PYTHONIOENCODING="cp936")
        self.assertEqual(p.returncode, 0, p.stderr)
        result = json.loads(p.stdout.decode("utf-8"))
        validate(result, "result")
        self.assertEqual(canonical(result), p.stdout)
        self.assertIn("\u79bb\u7ebf".encode("utf-8"), p.stdout)
        self.assertNotIn(b"timestamp", p.stdout)
        self.assertNotIn(str(FIXTURE).encode(), p.stdout)
        for _ in range(100):
            self.assertEqual(run(["open", SAMPLE, "--kb-root", str(FIXTURE)]), (p.stdout, 0))

    def test_cli_exits(self):
        for status, code, args in [("ok", 0, [SAMPLE]), ("invalid_request", 2, ["bad"]),
                                   ("snapshot_missing", 3, [SAMPLE, "--snapshot", PIN]),
                                   ("no_catalog", 3, [SAMPLE]), ("unavailable", 4, [ABSENT]),
                                   ("id_missing", 4, ["notfound@1.0.0"]),
                                   ("version_missing", 4, ["demo.sample@9.9.9"])]:
            p = cli("open", *args, root=FIXTURES / "empty" if status == "no_catalog" else FIXTURE)
            self.assertEqual(p.returncode, code)
            self.assertEqual(json.loads(p.stdout)["status"], status)
            self.assertFalse(p.stderr)


if __name__ == "__main__":
    unittest.main()
