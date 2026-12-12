"""ADR-0033 request precedence and host-path isolation."""
import unittest
import json

if __package__:
    from .support import Case, SAMPLE, cli
else:
    from support import Case, SAMPLE, cli


class RequestTests(Case):
    def test_invalid(self):
        for args, reason in [([], "ref_malformed"), (["foo"], "ref_malformed"),
                             (["demo@01.0.0"], "ref_malformed"),
                             ([SAMPLE, "--snapshot", "bad"], "snapshot_id_malformed"),
                             ([SAMPLE, "--kind", "xyz"], "unknown_kind"),
                             ([SAMPLE, "--kind", "tool,module"], "request_conflict"),
                             ([SAMPLE, "--kind", "tool", "--kind", "tool"], "request_conflict"),
                             ([SAMPLE, "--unknown"], "request_conflict")]:
            result = self.expect("invalid_request", *args, root=self.temp)
            self.assertEqual(result["reason"], reason)
            self.assertTrue(all(v is None for v in result["searched_scope"].values()))

    def test_kind_before_version(self):
        value = self.expect("invalid_request", "demo.sample@1.2.3", "--kind", "tool")
        self.assertEqual(value["reason"], "kind_mismatch")
        self.assertIsNotNone(value["snapshot_id"])

    def test_stdin(self):
        request = dict(command="open", ref=SAMPLE, schema="local-kb.request.v1")
        for body in (b"{", json.dumps(dict(request, root="bad")).encode()):
            response = cli("open", "--request", "-", stdin=body)
            self.assertEqual(response.returncode, 2)
            self.assertEqual(json.loads(response.stdout)["status"], "invalid_request")
        response = cli("open", "--request", "-", stdin=json.dumps(request).encode())
        self.assertEqual(response.returncode, 0)


if __name__ == "__main__":
    unittest.main()
