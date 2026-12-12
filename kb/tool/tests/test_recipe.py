"""Pinned recipe, consumer inputs and two host records, ADR-0033/34/35."""
from pathlib import Path
from unittest.mock import patch
import shutil
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import TOOL, FIXTURES, cli, digest, parse, read
else:
    from support import TOOL, FIXTURES, cli, digest, parse, read

from local_kb import admin_recipe
from local_kb.admin_snapshot import validate_root
from local_kb.admin_stats import stats
from local_kb.admin_template import check_source
from local_kb.kinds.recipe import validate

KB = TOOL.parent
FIX = FIXTURES / "recipe-l02"
PIN = "recipe.timer_score_display@0.1.0"
DEP = "ui.score_display@0.1.0"
PACKAGE = KB / "entries/recipe/recipe.timer_score_display/0.1.0"


def alias(*args, root=KB):
    return cli(*args, root=root, script="open_recipe.py")


class RecipeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {c["id"]: c for c in read(FIX / "cases.json")["cases"]}

    def test_uac_07_body_alias_and_pin(self):
        pin = read(KB / "snapshots/current.json")["snapshot_id"]
        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "recipe.json"
            result = alias("--snapshot", pin, PIN, "--log", str(log))
            self.assertEqual((result.returncode, result.stderr), (0, b""))
            self.assertEqual(result.stdout, log.read_bytes())
        self.assertEqual(result.stdout, cli("open", PIN, "--kind", "recipe", "--snapshot", pin,
                                            root=KB).stdout)
        entry = parse(result.stdout)["entry"]
        self.assertEqual(entry["details"]["dependencies"], [DEP])
        self.assertEqual(entry["lifecycle"], "candidate")
        self.assertEqual(entry["details"]["body"], (PACKAGE / "body.md").read_text(encoding="utf-8"))
        self.assertIn(DEP, entry["details"]["body"])
        self.assertEqual(entry["details"]["order"], [
            "mount_label", "connect_score_changed(int)", "show_initial_value", "start_timer"])

    def test_uac_07_missing_and_invalid(self):
        for ref, status in [(PIN[:-1] + "9", "version_missing"), ("unknown.mod@0.1.0", "id_missing")]:
            result = alias(ref)
            value = parse(result.stdout)
            self.assertEqual((result.returncode, value["status"]), (4, status))
            self.assertEqual(value["searched_scope"]["kind"], ["recipe"])
            self.assertTrue(value["searched_scope"]["snapshot_id"])
        for args, reason in [([], "target_empty"), ([" "], "target_empty"),
                             (["--kind", "recipe", PIN], "kind_override"),
                             ([PIN, "--kind=module"], "kind_override"), ([DEP], "kind_mismatch")]:
            result = alias(*args)
            value = parse(result.stdout)
            self.assertEqual((result.returncode, value["status"], value["reason"]),
                             (2, "invalid_request", reason))

    def test_uac_07_exact_dependency_no_fallback(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "fixtures/recipe-l02"
            shutil.copytree(FIX, root)
            for target, ref in [("module/ui.score_display", DEP), ("recipe/recipe.timer_score_display", PIN)]:
                path = root / "entries" / target / "0.1.0/body.md"
                original = path.read_bytes()
                path.unlink()
                for reason in ["file_missing", "digest_mismatch"]:
                    result = alias(PIN, root=root)
                    value = parse(result.stdout)
                    self.assertEqual((result.returncode, value["status"]), (4, "unavailable"))
                    self.assertNotIn("entry", value)
                    self.assertEqual(value["missing"], [dict(ref=ref, reason=reason,
                                                               path=path.relative_to(root).as_posix())])
                    path.write_bytes(b"replacement")
                path.write_bytes(original)

    def test_uac_08_project_and_flow_inputs(self):
        cases = self.cases
        for name in ("flow_direct", "project_many", "project_empty"):
            item = cases[name]
            trace = item["trace"]
            self.assertTrue(trace["candidate"] and item["binding"]["resources"])
            self.assertEqual(trace["binding"], name + "#/binding")
            self.assertEqual(trace["selection"], name + "#/selection")
            self.assertEqual(trace["evidence"]["replayed_flows"],
                             item["task"].get("affected_flows", ["F3"]))
            self.assertTrue(trace["evidence"]["observed"])
            keys = ("flow", "h4") if name == "flow_direct" else ("objective", "batch")
            self.assertEqual(trace["lookup"], {key: item["task"][key] for key in keys})
        self.assertEqual(len(cases), 19)
        self.assertTrue(all(c["fixture"] for c in cases.values()))
        self.assertEqual(cases["project_empty"]["task"]["affected_flows"], [])
        self.assertEqual(cases["project_many"]["task"]["affected_flows"], ["F2", "F3"])
        self.assertEqual(cases["flow_direct"]["task"]["h4"]["owner"], "F3")
        self.assertEqual(cases["wrong_h4"]["task"]["h4"]["owner"], "F2")
        self.assertFalse(cases["unsigned_h4"]["task"]["h4"]["confirmed"])
        for name, key in [("missing_batch", "batch"), ("missing_target", "objective"),
                          ("missing_list", "affected_flows"), ("missing_h4", "h4")]:
            self.assertNotIn(key, cases[name]["task"])
            self.assertTrue(cases[name]["local02_expected"].startswith("missing_"))

    def test_uac_09_module_version_and_replay(self):
        direct = self.cases["flow_direct"]
        self.assertEqual(direct["observation"], ["HUD 7", "HUD 9"])
        self.assertEqual(direct["selection"]["module"], DEP)
        self.assertEqual(self.cases["flow_replay"]["connections_after"], 1)
        self.assertNotIn("@", self.cases["direct_missing_version"]["selection"]["module"])

    def test_uac_10_pinned_dependencies_and_conflict(self):
        case = self.cases
        active = parse(alias(PIN, root=FIX).stdout)["entry"]
        self.assertEqual(active["details"]["dependencies"], [DEP])
        for kind in ("recipe", "module"):
            self.assertNotIn(kind, case["missing_" + kind]["selection"])
        for source in ("timer_recipe", "pickup_recipe"):
            self.assertEqual(case[source]["selection"], dict(mode="recipe", recipe=PIN, module=DEP))
        other = case["wrong_dependency"]["selection"]["module"]
        self.assertNotIn(other, active["details"]["dependencies"])
        self.assertEqual(parse(cli("open", other, root=FIX).stdout)["status"], "ok")
        unknown = case["unknown_recipe"]["selection"]["recipe"]
        self.assertEqual(parse(alias(unknown, root=FIX).stdout)["status"], "version_missing")

    def test_uac_11_hosts_and_registered_run(self):
        entry = read(PACKAGE / "entry.json")
        for field in ("timer_path", "pickup_path", "check_path"):
            path = entry["details"][field]
            check_source(path, (PACKAGE / path).read_bytes())
        record_dir = KB / "verifications/recipe/recipe.timer_score_display/0.1.0"
        record = read(sorted(record_dir.glob("VR-*.json"))[0])
        self.assertEqual(record["details"]["entry_sha256"], digest((PACKAGE / "entry.json").read_bytes()))
        self.assertEqual(record["details"]["hosts"], ["timer", "pickup"])
        self.assertEqual(record["details"]["updates_per_event"], 1)
        self.assertEqual((record["run_mode"], record["result"]), ("headless", "pass"))
        self.assertEqual(record["os"], "Windows")
        self.assertTrue(record["engine_version"].startswith("4.5.1."))
        with self.assertRaises(ValueError):
            validate(dict(entry, dependencies=[]))
        with self.assertRaises(ValueError):
            validate(dict(entry, details=dict(entry["details"], order=["start_timer"])))
        with self.assertRaises(ValueError):
            check_source("recipe/host.gd", b'OS.execute("program", [])')

    def test_uac_11_failed_import_appends_failure(self):
        with TemporaryDirectory() as temp:
            run = Path(temp) / "logs/verify"
            run.mkdir(parents=True)
            with (patch.object(admin_recipe, "ROOT", Path(temp) / "kb"),
                  patch.object(admin_recipe, "run_directory", return_value=run),
                  patch.object(admin_recipe, "preflight", return_value=("godot", "4.5.1", False)),
                  patch.object(admin_recipe, "extract_template", side_effect=ValueError("bad zip")),
                  patch.object(admin_recipe, "append_record", return_value="failure") as record):
                with self.assertRaisesRegex(ValueError, "verification failed"):
                    admin_recipe.verify_recipe(KB, None)
                record.assert_called_once()
                failure = record.call_args.args[-1]
                self.assertEqual(failure["result"], "fail")
                self.assertNotIn("updates_per_event", failure["details"])
                self.assertEqual(failure["raw_log"], "verify/failure.log")
                self.assertIn("bad zip", (run / "failure.log").read_text(encoding="utf-8"))

    def test_fixture_isolation_and_statistics(self):
        catalog = validate_root(KB)[0]
        counts = stats(catalog)["counts"]
        self.assertGreaterEqual(counts["module"], 1)
        self.assertGreaterEqual(counts["recipe"], 1)
        self.assertFalse(any(r["fixture"] for r in catalog["entries"]))
        fixture = validate_root(FIX)[0]
        self.assertTrue(all(r["fixture"] for r in fixture["entries"]))
        self.assertFalse(any(stats(fixture)["counts"].values()))
