"""Atomic module integration surface, ADR-0033/35/50."""
import unittest
from copy import deepcopy
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from unittest.mock import patch

if __package__:
    from .support import TOOL, cli, parse
else:
    from support import TOOL, cli, parse

from local_kb.admin_modules import stage
from local_kb.admin_snapshot import snapshot
from local_kb.admin_sources import check_dependencies
from local_kb.contracts import canonical, digest
from local_kb.admin_readonly import export_readonly
from local_kb.module_contract import project, validate_behavior, close_packages
from local_kb.catalog import load_catalog
from local_kb.kinds.module import SCORE, PULSE

ROOT = TOOL.parent
LEGACY = "kbs-f328bb9082a962b0"


def project_fixture(root, row):
    """The temporary input includes the test edits in its declared file digests."""
    declared = {name: digest((root / name).read_bytes()) for name in row["files"]}
    return project(root, dict(row, files=declared))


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
                    project_fixture(root, row)

    def test_resource_cycle_and_shared_font(self):
        row, base = self.with_contract(SCORE, self.score), Path("entries/module/ui.score_display/0.1.0")
        with TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(ROOT / base, root / base)
            script_path = self.score["script_path"]
            script = root / base / script_path
            original = script.read_text(encoding="utf-8")

            def probe(ref, entry):
                script.write_text(original + f'\nconst SUB = preload("res://{ref}")\n', encoding="utf-8")
                return project_fixture(root, entry)["details"]["module_package"]

            scene = row["details"]["scene_path"]
            for ref in (script_path, scene):
                with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, "module resource cycle"):
                    probe(ref, row)
            with self.assertRaisesRegex(ValueError, "unsafe path"):
                probe("modules/../outside.tres", row)

            # A cycle below the root can survive even if the scene is never revisited.
            for index, suffix in enumerate(("tres", "TRES", "TsCn", "GD")):
                with self.subTest(suffix=suffix):
                    nested = deepcopy(row)
                    leaf = f"modules/score_display/nested{index}.{suffix}"
                    path = root / base / leaf
                    body = (f'const BACK = preload("res://{script_path}")' if suffix == "GD" else
                            f'[ext_resource path="res://{script_path}"]')
                    path.write_text(body + "\n", encoding="utf-8")
                    nested["files"][(base / leaf).as_posix()] = digest(path.read_bytes())
                    with self.assertRaisesRegex(ValueError, "module resource cycle"):
                        probe(leaf, nested)

            # Quoted comment characters are data. Only real comments can be ignored.
            script.write_text(original + f'\nconst HASH = "#" # preload("res://{scene}")\n', encoding="utf-8")
            scene_file = root / base / scene
            original_scene = scene_file.read_text(encoding="utf-8")
            scene_file.write_bytes((original_scene + f'\n; example "res://{scene}"\n').encode())
            with self.subTest(example="comments"):
                package = project_fixture(root, row)["details"]["module_package"]
                self.assertEqual(package["graph"][script_path], [])
                self.assertNotIn(scene, package["graph"][scene])
            scene_file.write_text(original_scene, encoding="utf-8")
            script.write_text(original + f'\nvar x = ["#", preload("res://{scene}")]\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "module resource cycle"):
                project_fixture(root, row)

            font = "modules/score_display/fonts/Xolonium-Regular.ttf"
            package = probe(font, row)
            self.assertIn(font, package["graph"][scene])
            self.assertIn(font, package["graph"][script_path])
            self.assertEqual(package["copy_paths"].count(font), 1)

    def test_resource_literals_and_host_comments(self):
        row, base = self.with_contract(SCORE, self.score), Path("entries/module/ui.score_display/0.1.0")
        with TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / base
            shutil.copytree(ROOT / base, folder)
            script = folder / self.score["script_path"]
            original = script.read_text(encoding="utf-8")
            scene = row["details"]["scene_path"]

            def extend(source):
                script.write_bytes((original + "\n" + source + "\n").encode())
                return project_fixture(root, row)["details"]["module_package"]

            with self.subTest(case="empty"), self.assertRaisesRegex(ValueError, "invalid path"):
                extend('const INVALID = preload("res://")')
            with self.subTest(case="continued"), self.assertRaisesRegex(ValueError, "module resource cycle"):
                extend('const LOOP = preload("res:' + chr(92) + '\n//' + scene + '")')
            for leaf in ("part.GD", ".gd"):
                ref = "modules/score_display/" + leaf
                child = folder / ref
                child.write_bytes(b"func _input(event):\n    pass\n")
                row["files"][(base / ref).as_posix()] = digest(child.read_bytes())
                with self.subTest(leaf=leaf):
                    with self.assertRaisesRegex(ValueError, "host owns loop") as exc:
                        extend(f'const CHILD = preload("res://{ref}")')
                    self.assertIn(ref, str(exc.exception))
                del row["files"][(base / ref).as_posix()]
            ref = "modules/score_display/Player's.tres"
            child = folder / ref
            child.write_bytes(b'[gd_resource type="Resource" format=3]\n[resource]\n')
            row["files"][(base / ref).as_posix()] = digest(child.read_bytes())
            with self.subTest(case="quoted"):
                package = extend(f'const ITEM = preload("res://{ref}")')
                self.assertIn(ref, package["copy_paths"])
            del row["files"][(base / ref).as_posix()]
            script.write_bytes(original.encode())
            host_scene = folder / row["details"]["host_path"]
            text = host_scene.read_bytes()
            with self.subTest(case="old host"):
                host_scene.write_bytes(text + b'; [ext_resource path="res://example/old.gd"]\n')
                project_fixture(root, row)
            host_scene.write_bytes(text)
            host = folder / "example/score_host.gd"
            source = host.read_text(encoding="utf-8")
            self.assertIn("score_changed.connect(", source)
            host.write_bytes(source.replace("score_changed.connect(", "# score_changed.connect(").encode())
            with self.assertRaisesRegex(ValueError, "host signal wiring mismatch"):
                project_fixture(root, row)

    def test_indirect_file_and_parent_collision(self):
        rows, bridge = self.rows, "ui.bridge@0.1.0"
        rows[PULSE]["dependencies"] = [bridge]
        rows[bridge] = deepcopy(rows[SCORE])
        rows[bridge].update(id="ui.bridge", ref=bridge, dependencies=[SCORE])
        rows[bridge]["details"]["module_package"]["copy_paths"] = ["modules/bridge/main.gd"]
        check_dependencies(rows)
        close_packages(rows)
        self.assertEqual(rows[PULSE]["details"]["module_package"]["closure_refs"], sorted([bridge, SCORE]))
        rows[PULSE]["details"]["module_package"]["copy_paths"].append("modules/score_display/fonts")
        with self.assertRaisesRegex(ValueError, "module copy conflict: modules/score_display/fonts"):
            close_packages(rows)

    def test_new_version_omitting_known_license_does_not_activate(self):
        base = Path("entries/module/ui.score_display/0.1.0")
        for notice in ("fonts/LICENSE.txt", "LICENSE-demo.txt"):
            with self.subTest(notice=notice), TemporaryDirectory() as temp:
                root = Path(temp)
                shutil.copytree(ROOT / base, root / base)
                snapshot(root, "1")
                version = shutil.copytree(root / base, root / base.with_name("0.1.1"))
                item = version / "entry.json"
                entry = parse(item.read_bytes())
                entry["version"] = "0.1.1"
                entry["details"]["module_contract"] = deepcopy(self.score)
                license_path = "modules/score_display/" + notice
                entry["details"]["module_contract"]["license_paths"].remove(license_path)
                entry["files"] = [f for f in entry["files"] if f["path"] != license_path]
                (version / license_path).unlink()
                item.write_bytes(canonical(entry))
                with self.assertRaisesRegex(ValueError, "missing known resource license"):
                    snapshot(root, "2")
                self.assertEqual(load_catalog(root)["catalog_version"], "1")

    def test_changed_source_between_inventory_and_projection(self):
        font = "modules/score_display/fonts/Xolonium-Regular.ttf"
        with TemporaryDirectory() as temp:
            root = Path(temp)
            base = Path("entries/module/ui.score_display/0.1.0")
            shutil.copytree(ROOT / base, root / base)
            snapshot(root, "1")
            folder = root / "snapshots"
            before = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}

            def save_before_projection(owner, row):
                path.write_bytes(original + b"\n# edited since inventory\n")
                return project(owner, row)

            for name in (self.score["script_path"], *self.score["license_paths"], font):
                path = root / base / name
                original = path.read_bytes()
                with self.subTest(name=name), patch("local_kb.module_contract.project", save_before_projection):
                    with self.assertRaisesRegex(ValueError, "module source changed"):
                        snapshot(root, "2")
                    self.assertEqual(before, {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()})
                path.write_bytes(original)

    def test_cycle_keeps_active_snapshot_unchanged(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            base = Path("entries/module/ui.score_display/0.1.0")
            shutil.copytree(ROOT / base, root / base)
            snapshot(root, "1")

            def state():
                folder = root / "snapshots"
                return {p.relative_to(folder): p.read_bytes() if p.is_file() else None
                        for p in folder.rglob("*")}

            before = state()
            next_version = root / base.with_name("0.1.1")
            shutil.copytree(root / base, next_version)
            entry_path = next_version / "entry.json"
            entry = parse(entry_path.read_bytes())
            entry["version"] = "0.1.1"
            entry["details"]["module_contract"] = self.score
            script = next_version / self.score["script_path"]
            scene = entry["details"]["scene_path"]
            record = next(f for f in entry["files"] if f["path"] == self.score["script_path"])
            scene_file = next_version / scene
            scene_file.write_bytes(scene_file.read_bytes() + b'; old path="old_font.ttf"\n')
            next(f for f in entry["files"] if f["path"] == scene)["sha256"] = digest(scene_file.read_bytes())
            original = (root / base / self.score["script_path"]).read_bytes()
            for ref in ("res://" + scene, "res://" + self.score["script_path"], "res:" + chr(92) + "\n//" + scene):
                with self.subTest(ref=ref):
                    script.write_bytes(original + b"\n# note " + bytes([92]) + f'\nconst LOOP = preload("{ref}")\n'.encode())
                    record["sha256"] = digest(script.read_bytes())
                    entry_path.write_bytes(canonical(entry))
                    with self.assertRaisesRegex(ValueError, "module resource cycle"):
                        snapshot(root, "2")
                    self.assertEqual(state(), before)
            self.assertEqual(load_catalog(root)["catalog_version"], "1")

    def test_missing_indirect_module_is_not_substituted(self):
        rows = self.rows
        rows[PULSE]["dependencies"] = [SCORE]
        rows["ui.other@0.2.0"] = dict(rows[SCORE], id="ui.other", ref="ui.other@0.2.0", version="0.2.0")
        rows[SCORE]["dependencies"] = ["ui.other@0.1.0"]
        with self.assertRaisesRegex(ValueError, r"missing dependency: ui\.other@0\.1\.0"):
            check_dependencies(rows)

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
        with self.assertRaises(ValueError) as failure:
            close_packages(rows)
        path = rows[SCORE]["details"]["module_package"]["copy_paths"][0]
        self.assertEqual(str(failure.exception), f"module copy conflict: {path}")

    def test_file_blocks_dependency_directory_in_either_order(self):
        for first, second in ((SCORE, PULSE), (PULSE, SCORE)):
            with self.subTest(first=first):
                rows = deepcopy(self.rows)
                rows[first]["dependencies"] = [second]
                rows[PULSE]["details"]["module_package"]["copy_paths"].append(
                    "modules/SCORE_display/fonts")
                with self.assertRaisesRegex(ValueError, r"(?i)module copy conflict: modules/score_display/fonts"):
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
