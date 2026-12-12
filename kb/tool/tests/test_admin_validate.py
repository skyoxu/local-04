"""Source and tree isolation, ADR-0033/34."""
import unittest

if __package__:
    from .support import Case, SAMPLE, read, write, cli
else:
    from support import Case, SAMPLE, read, write, cli

from local_kb.admin_snapshot import validate_root
from local_kb.contracts import validate
from local_kb.paths import safe_relative


class ValidateTests(Case):
    def test_required_fields(self):
        validate_root(self.root)
        for field in ("provenance", "revision", "license"):
            obj = read(self.source())
            if field == "revision":
                del obj["provenance"][field]
            else:
                del obj[field]
            original = self.source().read_bytes()
            write(self.source(), obj)
            response = cli("validate", root=self.root, script="local_kb_admin.py")
            self.assertNotEqual(response.returncode, 0)
            self.assertIn(field, response.stderr.decode())
            self.source().write_bytes(original)

    def test_fixed_revision_and_trusted_kind_plugin(self):
        self.update(provenance=dict(source="example", revision="main"))
        with self.assertRaisesRegex(ValueError, "revision"):
            validate_root(self.root)
        self.update(provenance=dict(source="example", revision="v1"))
        (self.root / "entries/capability").rename(self.root / "entries/visual-ref")
        for path in self.root.glob("entries/visual-ref/*/*/entry.json"):
            write(path, dict(read(path), kind="visual-ref"))
        with self.assertRaisesRegex(ValueError, "visual_verification_required"):
            validate_root(self.root)

    def test_fixed_revisions(self):
        for rev in ("HEAD~1", "origin/release-2026", "refs/heads/v1", "v1^2", "HEAD@{1}"):
            with self.subTest(revision=rev), self.assertRaisesRegex(ValueError, "revision"):
                self.update(provenance=dict(source="example", revision=rev))
                validate_root(self.root)
        for rev in ("v1.2.3-rc.1", "4.5.1", "deadbee", "a" * 40):
            self.update(provenance=dict(source="example", revision=rev))
            validate_root(self.root)

    def test_safe_provenance(self):
        valid = dict(source="example", revision="1.0", path="docs/source.md",
                     url="https://example.org/docs/source.md")
        self.update(provenance=valid)
        validate_root(self.root)
        for field, value in (("path", "../outside"), ("path", r"docs\source.md"),
                             ("url", r"C:\source.md"), ("url", "http://example.org")):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "provenance." + field):
                self.update(provenance={**valid, field: value})
                validate_root(self.root)

    def test_artifacts_id_and_generated_content(self):
        self.update(id="artifacts")
        folder = self.source().parent.parent
        folder.rename(folder.with_name("artifacts"))
        cache = self.source("artifacts@1.0.0").parent / "artifacts"
        cache.mkdir()
        (cache / "output").write_bytes(b"\xff")
        catalog, _ = validate_root(self.root)
        self.assertIn("artifacts", {row["id"] for row in catalog["entries"]})

    def test_root_directory_case(self):
        for name in ("entries", "decisions"):
            path = self.root / name
            mixed = path.with_name(name.title())
            path.rename(mixed)
            with self.assertRaisesRegex(ValueError, "noncanonical|missing entries"):
                validate_root(self.root)
            mixed.rename(path)

    def test_fixture_path_budget(self):
        (self.temp / "entries").mkdir()
        prefix = self.source().parent.relative_to(self.root).as_posix() + "/"
        filename = "x" * (110 - len(prefix))
        self.source().with_name("body.md").rename(self.source().with_name(filename))
        files = read(self.source())["files"]
        files[0]["path"] = filename
        self.update(files=files)
        validate_root(self.temp)

    def test_both_isolation_directions(self):
        self.update(fixture=False)
        with self.assertRaisesRegex(ValueError, "entry.json.*fixture"):
            validate_root(self.root)
        self.update(fixture=True)
        formal = self.temp / "formal"
        self.root.rename(formal)
        with self.assertRaisesRegex(ValueError, "entry.json.*fixture"):
            validate_root(formal)

    def test_fixture_cannot_override_shipped_modules_or_contracts(self):
        write(self.root / "contracts/local-kb-entry.v1.schema.json", {"type": "number"})
        plugin = self.root / "tool/local_kb/kinds/capability.py"
        plugin.parent.mkdir(parents=True)
        plugin.write_text("raise RuntimeError('untrusted')\n", encoding="utf-8")
        validate_root(self.root)

    def test_dependencies(self):
        for dep in (SAMPLE, "foreign@1.0.0"):
            self.update(dependencies=[dep])
            with self.assertRaisesRegex(ValueError, "dependency"):
                validate_root(self.root)

    def test_reject_layout_and_encoding(self):
        for path in ("../a", "c:/x", "bad\\path", "file:stream", "A" * 121, "a/./b", "CON"):
            with self.assertRaises(ValueError):
                safe_relative(path)
        extra = self.source().with_name("extra")
        extra.write_bytes(b"orphan")
        with self.assertRaisesRegex(ValueError, "undeclared"):
            validate_root(self.root)
        extra.write_bytes(b"\xef\xbb\xbf")
        with self.assertRaisesRegex(ValueError, "BOM"):
            validate_root(self.root)
        extra.unlink()
        self.update(id="wrong")
        with self.assertRaisesRegex(ValueError, "identity"):
            validate_root(self.root)

    def test_verification(self):
        record = dict(schema="local-kb.verification.v1", engine_version="4.5.1", os="Windows",
                      result="pass", evidence_level="repo-verified", attachments=[], run_mode="other")
        with self.assertRaisesRegex(ValueError, "run_mode"):
            validate(record, "verification")
        path = self.root / "verifications/capability/demo.sample/1.0.0/VR-20261212-01.json"
        record.update(run_mode="headless")
        write(path, record)
        with self.assertRaisesRegex(ValueError, "raw_log"):
            validate_root(self.root)
        write(path, dict(record, raw_log="kb/verify/output.log"))
        validate_root(self.root)


if __name__ == "__main__":
    unittest.main()
