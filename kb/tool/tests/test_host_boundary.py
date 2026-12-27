"""Maintenance gate, ADR-0035 section 2. No fixture script is executed."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import FIXTURE, FIXTURES, TOOL, cli
else:
    from support import FIXTURE, FIXTURES, TOOL, cli

from local_kb.admin_boundary import check_source_text, scan_tree

NEGATIVE = FIXTURES / "host" / "negative"
RULES = {
    "external.gd": "external path",
    "plain.gd": "http://",
    "execute.gd": "OS.execute",
    "shell.gd": "OS.shell_open",
    "process.gd": "OS.create_process",
    "instance.gd": "OS.create_instance",
    "extension.tres": "gdextension",
    "pack.gd": "ProjectSettings.load_resource_pack",
    "resource.tscn": "external resource",
    "user.gd": "resource load",
    "outside.gd": "resource load",
    "relative.cfg": "external path",
    "project.godot": "external resource",
    "export_presets.cfg": "absolute export path",
    "path.gd": "path traversal",
    "file.gd": "external file access",
    "HTTPRequest.gd": "unguarded HTTPRequest",
    "HTTPClient.gd": "unguarded HTTPClient",
    "StreamPeerTCP.gd": "unguarded StreamPeerTCP",
    "WebSocketPeer.gd": "unguarded WebSocketPeer",
}


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "entries").mkdir()

    def validate(self, filename=None, rule=None):
        p = cli("validate", script="local_kb_admin.py", root=self.root)
        if filename is None:
            self.assertEqual(p.returncode, 0, p.stderr)
        else:
            self.assertEqual(p.returncode, 1, p.stderr)
            self.assertIn(filename, p.stderr.decode("utf-8"))
            self.assertIn("ADR-0035 " + rule, p.stderr.decode("utf-8"))

    def test_uac_19_reject_each_negative_rule_before_archiving(self):
        self.assertEqual(set(RULES), {p.name for p in NEGATIVE.iterdir()})
        shutil.copytree(NEGATIVE, self.root / "fixtures/host/negative")
        self.validate()
        for filename, rule in RULES.items():
            with self.subTest(filename=filename):
                target = self.root / "entries" / filename
                shutil.copyfile(NEGATIVE / filename, target)
                try:
                    self.validate("entries/" + filename, rule)
                finally:
                    target.unlink()

    def test_only_exact_negative_fixture_directory_is_exempt(self):
        shutil.copytree(FIXTURE, self.root / "fixtures/other")
        for folder in ["fixtures/other", "fixtures/ordinary", "fixtures/other/entries",
                       "fixtures/other/deep/negative", "fixtures/other/Negative", "fixtures/negative",
                       "entries/negative", "entries/a/b/c/artifacts", "entries/a/b/c/.godot"]:
            with self.subTest(folder=folder):
                path = self.root / folder / "bad.GD"
                path.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(NEGATIVE / "execute.gd", path)
                try:
                    self.validate(folder + "/bad.GD", "OS.execute")
                finally:
                    path.unlink()
        scan_tree(TOOL.parent)

    def test_allowed_local_paths_and_metadata(self):
        check_source_text("example.gd", 'var x = preload("res://scene.tscn")\n'
                          'FileAccess.open("user://save.dat", 1)\n# OS.execute("test")')
        check_source_text("src/export_presets.cfg", 'export_path="artifacts/game.exe"')
        for name, text in [
                ("other.cfg", 'export_path="build/game.exe"'),
                ("export_presets.cfg", 'other="build/game.exe"'),
                ("export_presets.cfg", 'exclude_filter="qa/*,C:/file"'),
                ("loader.gd", 'ResourceLoader.load(\n "user://scene.tscn"\n)'),
                ("loader.gd", 'load(path)'),
                ("loader.gd", 'var x = load("res://" + path)'),
                ("loader.gd", 'FileAccess.open("file://host/data", 1)'),
                ("plain.gdextension", "")]:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "ADR-0035"):
                check_source_text(name, text)

    def test_scene_requests_and_autoload(self):
        check_source_text("project.godot", '[autoload]\nMain="*res://main.gd"\nNext="res://next.gd"')
        for name, text, rule in [
                ("a.tscn", '[node name="Client" type="HTTPRequest"]', "unguarded"),
                ("a.gd", '$Client.request("https://example.invalid/")', "unguarded"),
                ("project.godot", '[autoload]\nMain="user://other.gd"', "external autoload"),
                ("project.godot", '[autoload]\nMain="*user://other.gd"', "external autoload")]:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, rule):
                check_source_text(name, text)

    def test_local_configuration_and_static_paths(self):
        check_source_text("a.gd", 'var path = "user://save.dat"\n'
                          'var settings := ConfigFile.new()\nsettings.load("user://config.cfg")\n'
                          'if has_node("HUD/Score"): pass')
        for scene in ("a.tscn", "a.TsCn"):
            with self.subTest(scene=scene):
                check_source_text(scene, '[node name="Score" type="Label" parent="HUD/Panel"]')
        for text in ['FileAccess.open(path, 1)', 'FileAccess.open("res://" + value, 1)',
                     'ResourceSaver.save(data, path)', 'ResourceLoader.load("user://config.cfg")',
                     'var scene_path: String = ProjectSettings.get_setting("application/run/main_scene")'
                     '\nfunc other(scene_path):\n    load(scene_path)']:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "ADR-0035"):
                check_source_text("qa/smoke.gd", text)

    def test_dot_named_script_uses_shared_source_check(self):
        from local_kb.admin_template import check_source
        source = (NEGATIVE / "external.gd").read_bytes()
        with TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "entries" / ".gd"
            target.parent.mkdir()
            target.write_bytes(source)
            with self.subTest(scan=True), self.assertRaisesRegex(ValueError, "external path"):
                scan_tree(root)
            with self.subTest(pack=True), self.assertRaisesRegex(ValueError, "external path"):
                check_source("modules/example/.gd", source)

    def test_require_both_guard_checks_on_same_destination(self):
        allowed = ('func connect_public():\n'
                   '    if OS.get_environment("GD_OFFLINE_MODE") == "1": return\n'
                   '    if "example.invalid" not in OS.get_environment("ALLOWED_EXTERNAL_HOSTS")'
                   '.split(","): return\n'
                   '    var req := HTTPRequest.new()\n'
                   '    add_child(req)\n'
                   '    req.request("https://example.invalid/path")')
        check_source_text("guarded.gd", allowed)
        for unsafe in [allowed.replace('== "1"', '== "0"'),
                       allowed.replace('not in', 'in'), allowed.replace('https://example', 'https://else'),
                       allowed + '\n    req.request("https://other.invalid/path")',
                       '# GD_OFFLINE_MODE ALLOWED_EXTERNAL_HOSTS\nHTTPRequest.new()']:
            with self.subTest(text=unsafe), self.assertRaisesRegex(ValueError, "unguarded"):
                check_source_text("bad.gd", unsafe)
