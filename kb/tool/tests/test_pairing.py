"""Pair policy and ranking tests for ADR-0055."""
import unittest

if __package__:
    from .support import TOOL, cli, parse
else:
    from support import TOOL, cli, parse


from copy import deepcopy
from local_kb.adaptation import infer as previous
from local_kb.adaptation_source import current
from local_kb.pairing_source import latest
from local_kb.pairing import infer
from mechanic_infer import check


class PairCLI(unittest.TestCase):
    def test_version(self):
        result = cli("--edition", "1.2.0", "list", root=None, script="mechanic_infer.py")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(parse(result.stdout)["inference_version"], "1.2.0")

    def test_version_boundary(self):
        result = cli("--edition", "1.1.0", "list", root=None, script="mechanic_infer.py")
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("policies", parse(result.stdout))


class ControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = latest()

    def request(self, policy):
        return dict(policy=policy, members=[self.data["items"][n]["ref"] for n in policy.split("+")])

    def test_all_policies_require_review_and_replay(self):
        self.assertEqual(len(self.data["pairs"]), 23)
        for name, rule in self.data["pairs"].items():
            req = self.request(name)
            draft = check(self.data, req)
            raw = check(self.data, dict(members=req["members"]))
            self.assertEqual(draft["status"], "review")
            self.assertEqual(draft["original_conflicts"], raw["conflicts"])
            self.assertEqual(raw["status"], "review" if rule["mode"] == "direct" else "blocked")
            self.assertTrue(draft["host_confirmation_required"])
            self.assertFalse(draft["h2_eligible"])
            self.assertEqual(check(self.data, draft["request"]), draft)
            self.assertFalse(draft["conflicts"])

    def test_owner_does_not_mutate_sources(self):
        before = deepcopy(self.data["items"])
        req = self.request("proximity_attack+platform_jump")
        out = check(self.data, req)
        self.assertEqual({h["port"] for h in out["handoff"]}, {"move_x", "move_y"})
        self.assertEqual(out["lifecycle"][req["members"][0]]["actions"], ["stance"])
        self.assertEqual(out["host_before_step"]["driver"], "platform_jump")
        self.assertEqual(self.data["items"], before)
        self.assertEqual(check(self.data, dict(members=req["members"]))["status"], "blocked")

    def test_variant_and_modal_release(self):
        req = self.request("disguise+branch_choice")
        req["members"][0] = "variant.disguise.field@0.1.0"
        out = check(self.data, req)
        self.assertIn(req["members"][0], out["conditions"])
        self.assertEqual(out["phases"]["branch_choice"], "dialogue")
        self.assertEqual(out["original_conflicts"][0][:2], ["input", "choose"])
        req = self.request("survival_cycle+craft")
        req["members"][0] = "variant.survival_cycle.side@0.1.0"
        out = check(self.data, req)
        self.assertEqual(out["handoff"][0]["port"], "gather")
        self.assertEqual(out["handoff"][0]["disabled_on"], "craft")

    def test_implicit_provider_and_clock(self):
        out = check(self.data, self.request("platform_jump+combo"))
        self.assertIn("melee", out["added"])
        self.assertTrue(any(h["kind"] == "camera" and h["disabled_on"] == "melee"
                            for h in out["handoff"]))
        alt = check(self.data, self.request("platform_jump+run_build"))
        self.assertEqual(alt["original_conflicts"][0][0], "clock")
        self.assertEqual(alt["phases"]["run_build"], "intermission")

    def test_reject_forged_policies(self):
        req = self.request("survival_cycle+craft")
        for invalid in (dict(req, policy="bad"), dict(req, policy=[]), dict(req, phases={}),
                        dict(req, bindings={}), dict(req, members=req["members"][::-1]),
                        dict(req, members=["variant.survival_cycle.side@9", req["members"][1]])):
            with self.assertRaises(ValueError):
                check(self.data, invalid)
        with self.assertRaises(ValueError):
            check(current(), req)

    def test_no_bypass_other_conflicts(self):
        req = self.request("aim_evade+projectile")
        data = deepcopy(self.data)
        data["items"]["projectile"]["profile"]["time"]["fixed_hz"] = 30
        with self.assertRaises(ValueError):
            check(data, req)

    def test_priority_and_evidence(self):
        for text in ("Top-down stealth puzzle. Move by sliding in a straight line.",
                     "Memory game with a spatial-memory test.",
                     "Platform jump with proximity attack."):
            prior = previous(current(), text)
            new = infer(self.data, text)
            self.assertCountEqual(prior["loops"], new["loops"])
            self.assertCountEqual(prior["guides"], new["guides"])
            self.assertEqual(new["suggestions"][0]["root"], new["references"][new["loops"][0]])
        out = infer(self.data, "Platform jump with proximity attack.")
        self.assertEqual(out["loops"][0], "proximity_attack")
        self.assertTrue(out["pairings"])
        self.assertIn("proximity_attack", out["priority_evidence"]["loops"])
        self.assertNotIn("proximity_attack", infer(self.data, "Platform jump without proximity attack.")["loops"])

    def test_missing_and_uncertain_disable_proposals(self):
        for text in ("Proximity attack with platform jump and netcode.",
                     "Survival crafting in side view on grid with crafting.",
                     "Tactics", "No platform jump."):
            self.assertFalse(infer(self.data, text)["pairings"])

    def test_metaphors_do_not_promote(self):
        for text, name in [("Typing game chases records", "pursuit"),
                           ("Platform jump draws a path of light", "draw_path")]:
            self.assertNotIn(name, infer(self.data, text)["priority_evidence"]["loops"])
