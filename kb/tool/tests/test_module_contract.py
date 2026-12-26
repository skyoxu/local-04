"""Atomic module integration surface, ADR-0033/35/50."""
import unittest
from copy import deepcopy
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

if __package__:
    from .support import TOOL, cli, parse
else:
    from support import TOOL, cli, parse

from local_kb.admin_modules import stage
from local_kb.admin_readonly import export_readonly
from local_kb.module_contract import project, validate_behavior, close_packages
from local_kb.catalog import load_catalog
from local_kb.kinds.module import SCORE, PULSE

ROOT = TOOL.parent
LEGACY = "kbs-f328bb9082a962b0"


class ContractSearch(unittest.TestCase):
    def query(self, *args):
        response = cli("query", "--kind", "module", *args, root=ROOT)
        body = parse(response.stdout)
        self.assertIn(body["status"], ("hit", "multiple", "zero_hit"), body)
        return {item["ref"]: item for item in body["candidates"]}

    def test_search_and_open(self):
        found = self.query("--filter", "driver=host", "--filter", "presentation_only=true")
        self.assertEqual(set(found), {PULSE, SCORE})
        for ref, item in found.items():
            opened = parse(cli("open", ref, root=ROOT).stdout)["entry"]
            self.assertEqual(opened["details"]["module_contract"], item["details"]["module_contract"])
            self.assertEqual(opened["lifecycle"], "candidate")

    def test_terms_and_facets(self):
        for term, ref in [("sample_at", PULSE), ("score_changed", SCORE),
                          ("\u7edd\u5bf9\u65f6\u95f4", PULSE), ("Xolonium", SCORE)]:
            with self.subTest(term=term):
                self.assertEqual(list(self.query("--text", term)), [ref])
        for field, ref in [("method=present", PULSE), ("signal=score_changed", SCORE),
                           ("clock=absolute", PULSE), ("writes=Label.text", SCORE),
                           ("reads=host.accepted", PULSE), ("dependency=Xolonium-Regular.ttf", SCORE)]:
            with self.subTest(field=field):
                self.assertEqual(list(self.query("--filter", field)), [ref])
        self.assertFalse(self.query("--filter", "writes=host.score"))

    def test_pinned_projection(self):
        self.assertFalse(self.query("--snapshot", LEGACY, "--filter", "driver=host"))
        old = load_catalog(ROOT, LEGACY)
        current = load_catalog(ROOT, "kbs-37d24b2a17e12684")
        rows = {x["ref"]: x for x in current["entries"]}
        self.assertEqual(old["decisions"], current["decisions"])
        for entry in old["entries"]:
            new = rows[entry["ref"]]
            if entry["kind"] == "module":
                self.assertNotIn("module_contract", entry["details"])
                self.assertEqual(new["entry_sha256"], entry["entry_sha256"])
                self.assertEqual(new["files"], entry["files"])
                self.assertEqual(new["verifications"], entry["verifications"])
            else:
                self.assertEqual(new, entry)



class ContractGuards(unittest.TestCase):
    def setUp(self):
        self.rows = {x["ref"]: x for x in load_catalog(ROOT)["entries"] if x["kind"] == "module"}
        self.pulse = self.rows[PULSE]["details"]["module_contract"]
        self.score = self.rows[SCORE]["details"]["module_contract"]

    def test_required_fields_and_permissions(self):
        for name in self.pulse:
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_behavior({k: v for k, v in self.pulse.items() if k != name})
        for bad in [dict(global_input="module"), dict(loop="module"), dict(placement="module"),
                    dict(clock_owner="module"), dict(clock="delta"), dict(sampler="present"),
                    dict(writes=self.pulse["writes"] * 2), dict(effects=["visual"]),
                    dict(writes=[dict(field="host.score", domain="visual", owner="module")]),
                    dict(writes=[dict(field="hp", domain="gameplay", owner="module")],
                         effects=["gameplay"])]:
            with self.subTest(change=bad), self.assertRaises(ValueError):
                validate_behavior(dict(self.pulse, **bad))

    def test_signal_and_method(self):
        for key, value in [("method", "missing"), ("parameters", "value: bool"),
                           ("signal", "other"), ("disconnect", "missing()")]:
            c = deepcopy(self.score)
            c["connections"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                project(ROOT, self.with_contract(SCORE, c))
        c = deepcopy(self.pulse)
        c["methods"][0]["parameters"] = "event_id: int"
        with self.assertRaisesRegex(ValueError, "signature"):
            project(ROOT, self.with_contract(PULSE, c))

    def with_contract(self, ref, contract):
        row = deepcopy(self.rows[ref])
        row["details"]["module_contract"] = contract
        row["facets"] = {}
        return row

    def test_new_version_requires_own_contract(self):
        row = deepcopy(self.rows[SCORE])
        del row["details"]["module_contract"]
        row["entry_sha256"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "missing module contract"):
            project(ROOT, row)

    def test_visual_state_is_checked_against_script(self):
        c = deepcopy(self.score)
        c["writes"][0]["field"] = "Label.tooltip_text"
        with self.assertRaisesRegex(ValueError, "undeclared visual write"):
            project(ROOT, self.with_contract(SCORE, c))

    def test_missing_font_or_license(self):
        for suffix in (".ttf", "fonts/LICENSE.txt"):
            row = self.with_contract(SCORE, self.score)
            row["files"] = {k: v for k, v in row["files"].items() if not k.endswith(suffix)}
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ValueError, "resource|license"):
                project(ROOT, row)

    def test_transitive_resources_and_callbacks(self):
        row = self.with_contract(SCORE, self.score)
        with TemporaryDirectory() as temp:
            root = Path(temp)
            base = Path("entries/module/ui.score_display/0.1.0")
            shutil.copytree(ROOT / base, root / base)
            script = root / base / self.score["script_path"]
            original = script.read_text(encoding="utf-8")
            for line, message in [('const SUB = preload("res://modules/other.tres")', "resource"),
                                  ("func _input(event): pass", "global input"),
                                  ("func _process(delta): pass", "loop")]:
                script.write_text(original + "\n" + line, encoding="utf-8")
                with self.subTest(line=line), self.assertRaisesRegex(ValueError, message):
                    project(root, row)

    def test_copy_dependency_and_conflict(self):
        rows = self.rows
        rows[PULSE]["dependencies"] = [SCORE]
        close_packages(rows)
        self.assertEqual(rows[PULSE]["details"]["module_package"]["closure_refs"], [SCORE])
        with TemporaryDirectory() as temp:
            target = Path(temp)
            stage(ROOT, rows, PULSE, target)
            self.assertFalse((target / "example").exists())
            for ref in (PULSE, SCORE):
                for path in rows[ref]["details"]["module_package"]["copy_paths"]:
                    self.assertTrue((target / path).is_file())
        rows[PULSE]["details"]["module_package"]["copy_paths"].append(
            rows[SCORE]["details"]["module_package"]["copy_paths"][0].upper())
        with self.assertRaisesRegex(ValueError, "conflict"):
            close_packages(rows)

    def test_independent_reader(self):
        with TemporaryDirectory() as temp:
            target = Path(temp) / "kb"
            export_readonly(ROOT, target)
            script = target / "tool/local_kb.py"
            self.assertFalse((target / "tool/local_kb/admin_modules.py").exists())
            self.assertFalse((target / "contracts/module-bindings.v1.json").exists())
            for verb in [("query", "--kind", "module", "--text", "sample_at"), ("open", PULSE)]:
                data = parse(cli(*verb, script=script, root=target).stdout)
                item = data["entry"] if verb[0] == "open" else data["candidates"][0]
                self.assertEqual(item["details"]["module_contract"], self.pulse)
            folder = target / "entries/module/ui.result_pulse/0.1.0"
            (folder / self.pulse["script_path"]).write_bytes(b"modified")
            data = parse(cli("open", PULSE, script=script, root=target).stdout)
            self.assertEqual(data["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
