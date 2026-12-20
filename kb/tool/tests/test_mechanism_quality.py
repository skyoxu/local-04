"""Offline metadata and optional example integrity. ADR-0045."""
import importlib.util
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


BASE = Path(__file__).resolve().parents[2] / "capabilities"
ROOT = BASE / "v26"
SPEC = importlib.util.spec_from_file_location("contrast", ROOT / "contrast.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def load(file):
    return json.loads(file.read_text("utf-8"))


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


class QualityTests(unittest.TestCase):
    def test_definition_and_reader_identity(self):
        for old, new in zip(load(BASE / "v25/receipts.json"), load(ROOT / "receipts.json"), strict=True):
            self.assertEqual(new["parent_zip_sha256"], old["zip_sha256"])
            self.assertNotEqual(new["zip_sha256"], old["zip_sha256"])
            for name in ("mode", "view_sha256", "snapshot_id", "catalog_version", "retrieval", "sources",
                         "stats", "filter_sha256", "ledger_sha256"):
                self.assertEqual(new[name], old[name])
            self.assertEqual(sha256((ROOT / "contrast.py").read_bytes()).hexdigest(), new["reader_sha256"])

    def test_filter_pins(self):
        author, evaluation = load(ROOT / "receipts.json")
        self.assertNotEqual(author["filter_sha256"], evaluation["filter_sha256"])
        self.assertIn("a2z", author["sources"])
        self.assertNotIn("a2z", evaluation["sources"])
        self.assertNotEqual(author["counterexamples_sha256"], evaluation["counterexamples_sha256"])

    def test_source_registers(self):
        for name, count in [("plays", 104), ("tasks", 72)]:
            data = (BASE / "v25" / (name + ".psv")).read_text("utf-8").splitlines()
            self.assertEqual(len(data), count)
            self.assertEqual(len({s.split("|")[0] for s in data}), count)
            self.assertTrue(all(s.split("|")[1] for s in data))

    def test_contrast_languages_and_scope(self):
        reviewed = set()
        for name in ("common", "author"):
            for line in (ROOT / (name + ".psv")).read_text("utf-8").splitlines():
                ref, kind, *fields = line.split("|")
                self.assertIn(kind, {"different", "insufficient", "coexists"})
                self.assertEqual(len(fields), 6)
                for zh, en in zip(fields[::2], fields[1::2]):
                    self.assertRegex(zh, r"[\u3400-\u9fff]")
                    self.assertRegex(en, "[A-Za-z]")
                self.assertNotIn((ref, fields[0]), reviewed)
                reviewed.add((ref, fields[0]))

    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.meta = dict(mode="evaluation", snapshot_id="test", filter_sha256="f" * 64, catalog_version="1.0.0")
        self.ref = "definition.demo@0.1.0"
        self.node = dict(level="L2", sha256="d" * 64, parents=["source"])
        pair = dict(en="test", zh="sample")
        item = dict(kind="different", origin="constructed", description=pair, similarity=pair, distinction=pair)
        self.group = dict(definition_sha256=self.node["sha256"], parents=["source"], examples=[item])

    def fixture(self):
        data = encode(dict(self.meta, schema="local-counterexamples.v1", counterexamples={self.ref: self.group}))
        raw = encode(dict(self.meta, nodes={self.ref: self.node, "other@1.0.0": self.node}))
        path = self.root / "bundle.zip"
        with ZipFile(path, "w") as archive:
            archive.writestr("counterexamples.json", data)
            archive.writestr("view.json", raw)
        pin = encode(dict(self.meta, zip_sha256=MODULE.digest(path.read_bytes()),
                          counterexamples_sha256=MODULE.digest(data), view_sha256=MODULE.digest(raw)))
        (self.root / "receipt.json").write_bytes(pin)
        return [self.root, MODULE.digest(pin), "evaluation", "test", self.meta["filter_sha256"]]

    def test_missing_is_unknown(self):
        reader = MODULE.Examples(*self.fixture())
        self.assertEqual(reader.lookup("other@1.0.0")["status"], "unknown")
        self.assertEqual(reader.lookup(self.ref)["status"], "ok")
        self.assertEqual(reader.lookup("definition.demo@0.1.1")["status"], "ref_missing")

    def test_wrong_origin(self):
        self.group["parents"] = ["another"]
        with self.assertRaises(ValueError):
            MODULE.Examples(*self.fixture())

    def test_wrong_definition(self):
        self.group["definition_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            MODULE.Examples(*self.fixture())

    def test_tampered_archive(self):
        params = self.fixture()
        with (self.root / "bundle.zip").open("ab") as out:
            out.write(b"tamper")
        with self.assertRaises(ValueError):
            MODULE.Examples(*params)

    def test_cross_mode_and_snapshot(self):
        args = self.fixture()
        for i in (1, 2, 3, 4):
            altered = args.copy()
            altered[i] = "wrong"
            with self.assertRaises(ValueError):
                MODULE.Examples(*altered)
