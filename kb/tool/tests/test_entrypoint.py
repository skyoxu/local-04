"""ADR-0034 runtime and offline checks."""
import ast
import json
import os
import subprocess
import sys
import unittest

if __package__:
    from .support import Case, SAMPLE, TOOL, FIXTURES, FIXTURE, cli
else:
    from support import Case, SAMPLE, TOOL, FIXTURES, FIXTURE, cli


class EntrypointTests(Case):
    def test_old_python(self):
        code = ("import sys,runpy;sys.version_info=(3,10);"
                "runpy.run_path(sys.argv[1],run_name='__main__')")
        p = subprocess.run([sys.executable, "-c", code, str(TOOL / "local_kb.py")],
                           capture_output=True, timeout=15)
        self.assertEqual(p.returncode, 5)
        self.assertFalse(p.stdout)
        self.assertIn(b"Python 3.11", p.stderr)

    def test_no_network_or_sibling_code(self):
        for path in TOOL.rglob("*.py"):
            source = path.read_text(encoding="utf-8")
            for token in ("new" + "rouge", "reward" + ".tscn", "reward" + "service", "reward" + ".basic"):
                self.assertNotIn(token, source.casefold())
            if "tests" in path.parts:
                continue
            for node in ast.walk(ast.parse(source)):
                if isinstance(node, ast.ImportFrom):
                    names = [node.module or ""]
                elif isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                else:
                    continue
                for name in names:
                    self.assertNotIn(name.split(".")[0], {"socket", "urllib", "http", "scripts"})

    def test_wrapper(self):
        wrapper = TOOL / "local-kb.cmd"
        self.assertNotIn(b"\n", wrapper.read_bytes().replace(b"\r\n", b""))
        if os.name == "nt":
            response = subprocess.run([str(wrapper), "open", "unknown@1.0.0",
                                       "--kb-root", str(FIXTURE)], capture_output=True, timeout=20)
            self.assertEqual(response.returncode, 4, response.stderr)
            self.assertEqual(json.loads(response.stdout)["status"], "id_missing")

    def test_game_tree_readonly(self):
        game = FIXTURES / "game-project"

        def tree():
            return {p: p.read_bytes() if p.is_file() else None for p in game.rglob("*")}

        before = tree()
        log = self.temp / "result.json"
        self.assertEqual(cli("open", SAMPLE, cwd=game).returncode, 0)
        response = cli("open", SAMPLE, "--log", str(log), cwd=game)
        self.assertEqual(response.stdout, log.read_bytes())
        failure = cli("open", SAMPLE, "--log", str(self.temp), cwd=game)
        self.assertTrue(failure.stderr)
        self.assertEqual(response.stdout, failure.stdout)
        self.assertEqual(before, tree())


if __name__ == "__main__":
    unittest.main()
