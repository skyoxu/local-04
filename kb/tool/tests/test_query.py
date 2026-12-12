"""Offline query contract through the CLI. See ADR-0033 and ADR-0034."""
import json
import shutil
import unittest
from unittest.mock import patch

if __package__:
    from .support import (ABSENT, COMPOSITE, FIXTURE, FIXTURES, RETIRED, SAMPLE,
                          Case, cli, digest, read, run, write)
else:
    from support import (ABSENT, COMPOSITE, FIXTURE, FIXTURES, RETIRED, SAMPLE,
                         Case, cli, digest, read, run, write)

from local_kb.admin_snapshot import snapshot
from local_kb.admin_stats import stats
from local_kb.catalog import load_catalog
from local_kb.matching import score, tokens


def tree(path):
    return {p.relative_to(path): digest(p.read_bytes()) if p.is_file() else None
            for p in path.rglob("*")}


class QueryTests(Case):
    def query(self, *args, code=0):
        raw, actual = run(["query", "--kind", "capability", "--kb-root", str(self.root), *args])
        self.assertEqual(actual, code, raw)
        return json.loads(raw)

    def test_uac_04_echo_empty_scope_and_zero_hit(self):
        write(self.root / "visibility_scopes.json", ["public", "private"])
        snapshot(self.root, "1")
        value = self.query("--scope", "private")
        self.assertEqual((value["status"], value["candidates"]), ("zero_hit", []))
        self.assertNotIn("count", json.dumps(value))
        miss = self.query("--text", "absent-token", "--filter", "foo=x")
        self.assertEqual(miss["status"], "zero_hit")
        self.assertEqual(miss["searched_count"], 0)
        self.assertEqual(miss["searched_scope"], dict(scope="public", kind=["capability"],
                         include_retired=False, filters={"foo": ["x"]},
                         catalog_version="1", snapshot_id=miss["snapshot_id"]))
        error = self.query("--scope", "other", code=2)
        self.assertEqual((error["status"], error["reason"]), ("invalid_request", "unknown_scope"))
        self.assertEqual(error["snapshot_id"], miss["snapshot_id"])

    def test_uac_19_retirement_and_snapshot(self):
        first = snapshot(self.root, "1")
        snapshot(self.root, "2")
        args = ["--text", RETIRED.split("@")[0]]
        self.assertEqual(self.query(*args)["status"], "zero_hit")
        value = self.query(*args, "--include-retired", "--snapshot", first["snapshot_id"])
        self.assertEqual(value["catalog_version"], "1")
        self.assertTrue(value["searched_scope"]["include_retired"])
        self.assertEqual(value["candidates"][0]["lifecycle"], "retired")
        bad = self.query("--snapshot", "kbs-0000000000000000", code=3)
        self.assertEqual(bad["status"], "snapshot_missing")

    def test_uac_17_filter_logic_and_truncation(self):
        self.update(facets=dict(number=3, tag=["a", "b"], active=False))
        self.update(COMPOSITE, facets=dict(tag=["a", "c"], active=True))
        snapshot(self.root, "1")
        args = ["--filter", "tag=c", "--filter", "tag=b"]
        value = self.query(*args, "--limit", "1")
        self.assertTrue(value["truncated"])
        self.assertEqual(value["status"], "multiple")
        self.assertEqual(len(value["candidates"]), 1)
        self.assertEqual(value["searched_count"], 2)
        value = self.query(*args, "--filter", "number=3", "--filter", "active=false")
        self.assertEqual(value["status"], "hit")
        self.assertEqual(value["candidates"][0]["ref"], SAMPLE)

    def test_tiebreak_numeric_versions_present_first(self):
        for v in ("1.2.0", "1.10.0"):
            ref = SAMPLE.replace("1.0.0", v)
            shutil.copytree(self.source().parent, self.source(ref).parent)
            self.update(ref, version=v)
        snapshot(self.root, "1")
        value = self.query("--text", " ! ", "--kind", "tool,capability")
        self.assertEqual(value["request"]["kind"], ["capability", "tool"])
        self.assertEqual([i["ref"] for i in value["candidates"]],
                         [COMPOSITE, "demo.sample@1.10.0", "demo.sample@1.2.0", SAMPLE, ABSENT])
        self.assertTrue(all(i["score"] == 0 for i in value["candidates"]))

    def test_integer_scores_alias_and_exact_coexist(self):
        self.update(COMPOSITE, aliases=["DEMO.SAMPLE"])
        snapshot(self.root, "1")
        candidates = self.query("--text", "demo.sample")["candidates"]
        self.assertEqual([i["score"] for i in candidates], [1100, 400])
        self.assertIn("exact_id", candidates[0]["reasons"])
        self.assertIn("alias", candidates[1]["reasons"])
        self.assertEqual(score(candidates[0], "demo xyz", ["demo", "xyz"])[0], 50)
        self.assertIsNone(score(candidates[0], "", ["demo", "xyz", "abc"]))
        self.assertEqual(tokens("\u9ad8\u901f\u7a7f\u5899"),
                         ["\u9ad8\u901f\u7a7f\u5899", "\u9ad8\u901f", "\u901f\u7a7f", "\u7a7f\u5899"])

    def test_projection_preserves_pinned_sources_and_differences(self):
        self.update(details=dict(difference="delta", defaults={"a": 1}, conflicts=["x"]))
        snapshot(self.root, "1")
        original = read(self.source())
        self.update(details=dict(difference="unregistered change"))
        value = self.query("--text", "demo.sample")["candidates"][0]
        for key in ("details", "license", "provenance"):
            self.assertEqual(value[key], original[key])
        self.assertEqual(value["difference"], "delta")

    def test_uac_04_request_conflicts_before_catalog_load(self):
        for args in [[], ["--kind", "tool,"], ["--kind", "other"],
                     ["--kind", "tool", "--filter", "=foo"], ["--kind", "tool", "--limit", "0"],
                     ["--kind", "tool", "--filter", "x"], ["--kind", "tool", SAMPLE],
                     ["--kind", "tool", "--request", "-"], ["--kind", "tool", "--desktop", "x"]]:
            raw, code = run(["query", "--kb-root", str(self.temp), *args])
            self.assertEqual(code, 2, raw)
            self.assertEqual(json.loads(raw)["status"], "invalid_request")
        self.expect("invalid_request", SAMPLE, "--text", "ignored")
        self.assertEqual(self.query(code=3)["status"], "no_catalog")

    def test_invalid_query_after_host_flags_keeps_command(self):
        raw, code = run(["--kb-root", "open", "query"])
        value = json.loads(raw)
        self.assertEqual(code, 2)
        self.assertEqual(value["reason"], "kind_required")
        self.assertEqual((value["command"], value["request"]["command"]), ("query", "query"))

    def test_stdin_strict_and_equivalent(self):
        req = {"schema": "local-kb.request.v1", "command": "query", "kind": ["tool"],
               "filters": {"operation": ["x"]}, "env": {"desktop": True}}
        proc = cli("query", "--request", "-", stdin=json.dumps(req).encode())
        other = cli("query", "--kind", "tool", "--filter", "operation=x", "--desktop", "true")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, other.stdout)
        for extra in [dict(host="x"), dict(env=dict(bad=True)), dict(limit=False),
                      dict(filters={"": ["a"]}), dict(text=7), dict(scope=None)]:
            proc = cli("query", "--request", "-", stdin=json.dumps(dict(req, **extra)).encode())
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stdout)["status"], "invalid_request")

    def test_offline_replay_and_no_game_writes(self):
        game = FIXTURES / "game-project"
        args = ["query", "--kind", "capability", "--text", "demo.sample"]
        before = tree(game), tree(FIXTURE)
        baseline = cli(*args, cwd=game)
        self.assertEqual(baseline.returncode, 0)
        with patch("socket.socket", side_effect=AssertionError("Unexpected network access")):
            for _ in range(100):
                self.assertEqual(run([*args, "--kb-root", str(FIXTURE)]), (baseline.stdout, 0))
        target = self.temp / "result.json"
        logged = cli(*args, "--log", str(target), cwd=game)
        self.assertEqual(target.read_bytes(), baseline.stdout)
        self.assertEqual(logged.stdout, baseline.stdout)
        self.assertEqual((tree(game), tree(FIXTURE)), before)

    def test_uac_17_operation_environment_never_filters(self):
        item = dict(read(self.source()), kind="tool", id="editor", files=[], title="test/editor",
                    facets=dict(operation=["create", "capture"]),
                    details=dict(requirements=dict(godot_version="4.6", python_version="3.13"),
                                 operation_requirements=dict(capture=dict(desktop=True))))
        write(self.root / "entries/tool/editor/1.0.0/entry.json", item)
        snapshot(self.root, "1")

        def find(operation, *args):
            value = self.query("--kind", "tool", "--filter", "operation=" + operation, *args)
            self.assertEqual(value["status"], "hit")
            return value["candidates"][0]

        self.assertEqual(find("create")["compatibility"], "needs_verification")
        old = find("create", "--godot-version", "4.5")
        self.assertEqual(old["compatibility"], "unmet_conditions")
        self.assertEqual(old["unmet_conditions"], ["godot_version"])
        env = ["--godot-version", "4.10", "--python-version", "3.13", "--desktop", "false"]
        self.assertEqual(find("create", *env)["compatibility"], "applicable")
        self.assertEqual(find("capture", *env)["compatibility"], "unmet_conditions")
        self.assertEqual(find("capture", *env)["readiness"], "installable")
        self.assertEqual(find("create", *env, "--installed-tool", "test/editor")["readiness"],
                         "installed")

    def test_unknown_platform_and_installed_tool_membership(self):
        self.update(facets=dict(os=["Windows"]), details=dict(
            language=["GDScript"], requirements=dict(installed_tool="editor")))
        snapshot(self.root, "1")
        flags = ["--text", "demo.sample", "--installed-tool", "other", "--installed-tool", "Editor"]
        item = self.query(*flags)["candidates"][0]
        self.assertEqual(item["compatibility"], "needs_verification")
        self.assertEqual(item["missing_conditions"], ["language", "os"])
        self.assertEqual(item["unmet_conditions"], [])
        item = self.query(*flags, "--os", "Windows", "--language", "GDScript")["candidates"][0]
        self.assertEqual(item["compatibility"], "applicable")

    def test_operation_alternatives_must_not_ignore_shared_failures(self):
        self.update(facets=dict(operation=["check", "capture", "record"]), details=dict(
            operation_requirements=dict(capture=dict(desktop=True), record=dict(desktop=True))))
        snapshot(self.root, "1")
        flags = ["--filter", "operation=capture", "--filter", "operation=record"]
        self.assertEqual(self.query(*flags)["candidates"][0]["compatibility"], "needs_verification")
        flags.extend(["--desktop", "false"])
        item = self.query(*flags)["candidates"][0]
        self.assertEqual(item["compatibility"], "unmet_conditions")
        self.assertEqual(item["unmet_conditions"], ["desktop"])
        item = self.query(*flags, "--filter", "operation=check")["candidates"][0]
        self.assertEqual(item["compatibility"], "applicable")
        self.assertEqual(item["by_operation"]["record"]["compatibility"], "unmet_conditions")

    def test_projected_paths_must_stay_relative(self):
        for path in ("C:/work/example", "/tmp/example", "../example", r"\\server\share"):
            self.update(details={"artifacts": [{"path": path}]})
            with self.assertRaisesRegex(ValueError, "unsafe path"):
                snapshot(self.root, "1")
        self.update(details={"artifacts": [{"path": "examples/demo.md"}]})
        snapshot(self.root, "1")

    def test_stats_distinct_live_ids_and_template_counts(self):
        snapshot(self.root, "1")
        catalog = load_catalog(self.root)
        self.assertEqual(sum(stats(catalog)["counts"].values()), 0)
        for entry in catalog["entries"]:
            entry["fixture"] = False
        row = catalog["entries"][0]
        catalog["entries"].extend([row, dict(row, id="runtime", kind="engineering-template",
                                            maturity="reference-implementation"),
                                   dict(row, id="setup", kind="engineering-template",
                                        maturity="guidance", archive_state="present")])
        catalog["entries"][-2]["archive_state"] = "present"
        counts = stats(catalog)
        self.assertEqual(counts["counts"]["capability"], 2)
        self.assertEqual(counts["engineering_template"], {"runtime": 1, "guidance": 1})
        proc = cli("stats", root=self.root, script="local_kb_admin.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(sum(json.loads(proc.stdout)["counts"].values()), 0)


if __name__ == "__main__":
    unittest.main()
