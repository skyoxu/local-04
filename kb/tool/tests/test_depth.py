"""Candidate-only integration tests for ADR-0052."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import unittest

if __package__:
    from .support import TOOL, cli, parse
else:
    from support import TOOL, cli, parse

from local_kb.composition import validate_plan
from local_kb.depth import SCHEMA, check_depth, load_depth
from local_kb.expanded_candidates import load_expanded, trace


ROOT = TOOL.parent


class DepthCLI(unittest.TestCase):
    def call(self, *args):
        return cli(*args, root=ROOT, script="mechanic_candidates.py")

    def get(self, *args):
        result = self.call(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        d = parse(result.stdout)
        self.assertFalse(d["h2_eligible"])
        return d

    def test_current(self):
        d = self.get("verify")
        self.assertEqual((d["skeletons"], d["presets"], d["guides"]), (39, 6, 44))
        self.assertEqual(d["combinations"], 16)

    def test_plan(self):
        d = self.get("compose", "arena_run@0.1.0")
        self.assertIn("skeleton.projectile@0.4.0", d["plan"]["initialize"])
        self.assertEqual(d["plan"]["destroy"], d["plan"]["initialize"][::-1])

    def test_optional_member_and_reverse(self):
        key = "arena_run@0.1.0"
        extra = "skeleton.growth@0.3.0"
        result = self.get("compose", key, "--without", extra)["plan"]
        for field in ("initialize", "settlement", "lifecycle", "routes", "destroy", "optional"):
            self.assertNotIn(extra, result[field])
        related = self.get("combinations", "--member", "skeleton.projectile@0.4.0")
        self.assertIn(key, [x["ref"] for x in related["examples"]])
        self.assertTrue(self.get("trace", "skeleton.projectile@0.4.0")["examples"])

    def test_reject_unsupported_plans(self):
        for args in [("compose", "arena_run@0.2.0"),
                     ("compose", "arena_run@0.1.0", "--without", "skeleton.projectile@0.4.0"),
                     ("compose", "arena_run@0.1.0", "--package-version", "3.0.0"),
                     ("combinations", "--member", "skeleton.ball@0.3.0")]:
            with self.subTest(args=args):
                result = self.call(*args)
                self.assertEqual(result.returncode, 1)
                self.assertIn(b"validation failed", result.stderr)
                self.assertFalse(result.stdout)

    def test_filter_by_policy(self):
        for flags, expected in [
                (["--response", "rigid", "--effect", "multi_target"], "ball"),
                (["--response", "vehicle", "--gesture", "hold"], "vehicle"),
                (["--gesture", "buffered", "--subcycle", "chain"], "combo"),
                (["--serialize", "science", "--regions", "connected"], "research"),
                (["--timer", "deadline", "--interrupt", "resume", "--scale", "scaled"], "schedule"),
                (["--exclusive", "account", "--stack", "reject"], "market")]:
            refs = [x["ref"] for x in self.get("filter", *flags)["matches"]]
            self.assertIn("skeleton." + expected + "@0.4.0", refs)
        self.assertFalse(self.get("filter", "--clock", "turn", "--response", "rigid")["matches"])

    def test_new_guide_and_capability(self):
        sports = self.get("guide", "sports@0.1.0")
        self.assertIn("skeleton.ball@0.4.0", [x["skeleton"] for x in sports["links"]])
        shot = self.get("open", "skeleton.projectile@0.4.0")
        self.assertIn("combat.shot@0.1.0", shot["capabilities"])
        self.assertEqual(shot["profile"]["motion_physics"]["responses"], ["projectile", "kinematic"])
        self.assertNotIn("combat.shot@0.1.0", self.get("open", "skeleton.ranged@0.3.0")["capabilities"])


class DepthContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h, cls.rows, cls.profiles, cls.links, cls.g, cls.plans = load_depth(ROOT)
        cls.schema = parse((ROOT / SCHEMA).read_bytes())

    def test_overlay_only(self):
        header, rows, profiles, links, graph = load_expanded(ROOT)
        self.assertEqual(header["manifest_sha256"], self.h["base_sha256"])
        self.assertEqual(self.links[:len(links)], links)
        self.assertEqual(len(self.links), 114)
        for ref, base in profiles.items():
            for axis, old in base.items():
                actual = self.profiles[ref][axis]
                self.assertEqual(old, {k: actual[k] for k in old})
                self.assertGreater(len(actual), len(old))
        self.assertEqual(self.g["adapters"], graph["adapters"])
        self.assertEqual((len(self.profiles), len(profiles)), (45, 33))

    def test_new_members_and_links(self):
        used = {ref for plan in self.plans.values() for ref in plan["settlement"]}
        new = {ref for ref in self.profiles if ref.endswith("@0.4.0")}
        self.assertEqual(len(new), 12)
        self.assertLessEqual(new, used)
        for ref in new:
            self.assertEqual(len(self.profiles[ref]), 8)
            self.assertFalse(self.rows[ref]["facets"]["primary_eligible"])
            edges = trace(ref, self.rows, self.links, self.g)["edges"]
            self.assertEqual({e["relation"] for e in edges}, {"guide", "related_capability"})
            for edge in edges:
                other = edge["source"] if edge["target"] == ref else edge["target"]
                self.assertIn(edge, trace(other, self.rows, self.links, self.g)["edges"])

    def test_focused_evidence_and_payloads(self):
        for owner, bad, field in [("ranking", "progress.sequence", "finishes"),
                                  ("cascade", "puzzle.clear", "chain"),
                                  ("combo", "input.buffer", "step"),
                                  ("match", "match.round", "period"),
                                  ("projectile", "attack.instant", "contacts"),
                                  ("vehicle", "motion.ball", "position"),
                                  ("schedule", "economy.trade", "completed")]:
            ref = "skeleton." + owner + "@0.4.0"
            self.assertNotIn(bad+"@0.1.0", self.g["capabilities"][ref])
            signal = self.profiles[ref]["integration"]["events"][0]
            self.assertIn(field, [item["name"] for item in signal["args"]])

    def test_each_axis_rejects_inconsistent_data(self):
        for name, axis, field, value in [
                ("push", "space", "coordinates", "world"),
                ("match", "time", "clocks", ["turn", "audio"]),
                ("combo", "input", "buffer_ms", 0),
                ("vehicle", "motion_physics", "responses", ["rigid"]),
                ("push", "camera", "effects", ["target_lock"]),
                ("research", "integration", "serialize", ["missing"]),
                ("ball", "loop", "interrupt", "rollback"),
                ("market", "resources_rules", "priority", ["commit", "validate"])]:
            p = deepcopy(self.profiles["skeleton." + name + "@0.4.0"])
            p[axis][field] = value
            with self.subTest(axis=axis), self.assertRaises(ValueError):
                check_depth(p, self.schema)

    def test_reject_unknown_controllers_versions_and_dependencies(self):
        ref = "arena_run@0.1.0"
        plan = self.plans[ref]
        for path, value in [
                (["clock_owner"], "projectile"), (["input_owner"], "topdown_move"),
                (["members", 1, "ref"], "skeleton.topdown_move@0.0.1"),
                (["members", 2, "state"], plan["members"][1]["state"]),
                (["members", 2, "actions"], ["move_x"]),
                (["routes", plan["settlement"][2], "from"], plan["settlement"][3]),
                (["routes", plan["settlement"][1], "signal", "args"], []),
                (["destroy"], plan["settlement"]), (["settlement"], plan["destroy"]),
                (["optional"], plan["settlement"][1:]), (["excludes"], [plan["root"]])]:
            broken = deepcopy(plan)
            obj = broken
            for part in path[:-1]:
                obj = obj[part]
            obj[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate_plan(ref, broken, self.rows, self.profiles)

    def test_same_phase_requires_disjoint_inputs_and_matching_rates(self):
        key = "arena_run@0.1.0"
        for mode, reason in [("clock", "fixed rates"), ("input", "active input")]:
            plan = deepcopy(self.plans[key])
            profiles = deepcopy(self.profiles)
            member = plan["members"][2]
            target = profiles[member["ref"]]
            if mode == "clock":
                target["time"]["fixed_hz"] = 30
            else:
                target["integration"]["actions"] = ["move_x"]
                member["actions"] = ["move_x"]
            with self.assertRaisesRegex(ValueError, reason):
                validate_plan(key, plan, self.rows, profiles)

    def test_no_support_as_root(self):
        ref = "duel@0.1.0"
        rows = deepcopy(self.rows)
        rows[self.plans[ref]["root"]]["details"]["role"] = "support"
        with self.assertRaisesRegex(ValueError, "loop role"):
            validate_plan(ref, self.plans[ref], rows, self.profiles)

    def test_no_fallback_when_damaged(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "mechanics/v4"
            shutil.copytree(ROOT / "mechanics/v4", folder)
            for item in folder.glob("*.json"):
                raw = item.read_bytes()
                item.write_bytes(raw + b" ")
                with self.subTest(item=item.name), self.assertRaisesRegex(ValueError, "drift"):
                    load_depth(Path(tmp))
                item.write_bytes(raw)
