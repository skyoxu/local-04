"""Exercise verified Local 04 v2 bundles at the public boundary. ADR-0040, ADR-0045."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

KB = Path(__file__).resolve().parents[2]
V28 = KB / "capabilities/v28"


def inputs():
    for row in (V28 / "regression.psv").read_text(encoding="utf8").splitlines():
        if row and not row.startswith("#"):
            yield row.split("|")


class Candidate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.tmp = Path(cls.directory.name)
        folder = KB / "releases/v2.8/author"
        receipt = folder / "receipt.json"
        manifest = json.loads((KB / "releases/manifest.json").read_bytes())
        assert hashlib.sha256(receipt.read_bytes()).hexdigest() == manifest["v2.8/author"]["receipt_sha256"]
        cls.pin = json.loads(receipt.read_bytes())
        file = folder / "bundle.zip"
        assert hashlib.sha256(file.read_bytes()).hexdigest() == cls.pin["zip_sha256"]
        with ZipFile(file) as package:
            package.extractall(cls.tmp)
        cls.view = json.loads((cls.tmp / "view.json").read_bytes())

    def send(self, items):
        pin = self.pin
        request = dict(schema="local-capability.request.v2", mode="author", snapshot_id=pin["snapshot_id"],
                       filter_sha256=pin["filter_sha256"], items=[dict(x, id=str(i)) for i, x in enumerate(items)])
        reply = subprocess.check_output([sys.executable, "-B", "-I", "reader25.py", "--mode", "author",
                                         "--view-sha256", pin["view_sha256"]],
                                        cwd=self.tmp, input=json.dumps(request).encode(), timeout=150)
        result = json.loads(reply)
        self.assertEqual(result["status"], "batch")
        self.assertEqual(len(result["items"]), len(items))
        return result["items"]

    def test_sync_link(self):
        base = "definition.o:sync_window@0.1.0"
        target = "definition.o:rhythm_timing@0.1.0"
        a, b = self.send([dict(command="relations", ref=base, direction="out"),
                          dict(command="relations", ref=target, direction="in")])
        for reply in (a, b):
            found = [e for e in reply["edges"] if e["from"] == base and e["to"] == target]
            self.assertEqual(len(found), 1)
            self.assertIn("requires", found[0]["basis"])
            self.assertEqual(found[0]["pointer"], "/relationships/0")

    def test_evidence_opens(self):
        results = self.send([dict(command="open", ref=f"definition.c:{k}@0.1.0") for k, *_ in inputs()])
        self.assertEqual(len(results), 11)
        for row in results:
            self.assertEqual(row["status"], "ok")
            self.assertIn(row["node"]["quote"], row["originals"][0]["text"].replace("\r\n", "\n"))
            node = row["node"]
            self.assertTrue(node["review_notes"])
            self.assertEqual(node["parents"], [o["key"] for o in row["originals"]])
            self.assertEqual(node["parents"], [d["key"] for d in node["provenance"]])
            expected = {"refocus": "half_beat_bell", "history": "u003_acting_human_again", "reset_scope": "seamline"}
            slug = node["id"].split(":")[1]
            self.assertEqual(len(node["parents"]), 2 if slug in expected else 1)
            if slug in expected:
                self.assertIn(expected[slug], node["parents"][1])

    def test_pairs(self):
        for col in (2, 3, 4):
            res = self.send([dict(command="query", text=row[col], level="L2", profile="D") for row in inputs()])
            for (k, label, *_), item in zip(inputs(), res, strict=True):
                with self.subTest(case=label, col=col):
                    found = [a["node"]["id"] for a in item["matches"][:10 if col == 3 else 3]]
                    self.assertEqual("definition.c:" + k in found, col != 3, found)

    def test_projection_and_scope(self):
        q = dict(command="query", text="出售炮塔按原价返还，保留冷却时间", level="L2", profile="D")
        results = self.send([q, dict(q, source="ogm"), dict(q, source="glb"),
                             dict(q, text="出售旧塔"), dict(q, text="该物品按原价返还"),
                             dict(q, text="出售旧塔不按原价返还"), dict(q, text="缺件则拒绝，日期不匹配则退回"),
                             dict(q, text="时间差在窗口内未命中"), dict(q, text="时间差在判定窗口内未命中"),
                             dict(q, text="时间差在命中窗口内未命中")])
        targets = {"definition.c:" + k for k, *_ in inputs()}
        for i, reply in enumerate(results):
            found = [m for m in reply["matches"] if m["node"]["id"] in targets]
            self.assertEqual(len(found), int(i < 2), i)
            if found:
                self.assertEqual(found[0]["node"]["id"], "definition.c:resale")
                self.assertTrue(found[0]["comparison"]["candidate_only"])
                self.assertEqual(found[0]["comparison"]["relation"], "related")

    def test_no_fallback(self):
        ref = "definition.c:history@0.1.0"
        bad, = self.send([dict(command="open", ref=ref.replace("@0.1.0", "@0.2.0"))])
        self.assertEqual(bad["status"], "version_missing")
        request = dict(schema="local-capability.request.v2", mode="author", command="open", ref=ref,
                       filter_sha256=self.pin["filter_sha256"], snapshot_id=self.pin["snapshot_id"])
        for delta, status in [({"mode": "evaluation"}, "isolation_failed"),
                              ({"filter_sha256": ""}, "isolation_failed"),
                              ({"snapshot_id": self.pin["baseline"]}, "snapshot_missing")]:
            reply = subprocess.run([sys.executable, "-B", "-I", "reader25.py", "--mode", "author",
                                    "--view-sha256", self.pin["view_sha256"]], cwd=self.tmp,
                                   input=json.dumps(dict(request, **delta)).encode(), stdout=subprocess.PIPE,
                                   timeout=150)
            self.assertEqual(json.loads(reply.stdout)["status"], status)
