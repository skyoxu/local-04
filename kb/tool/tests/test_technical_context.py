"""Regression boundaries for corroborated game actions. ADR-0061."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

if __package__:
    from .support import cli, parse
else:
    from support import cli, parse

from local_kb.context_reader import Reader
from local_kb.context_source import context
from local_kb.pairing import proposal


class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = context()
        cls.reader = Reader(cls.data)

    def test_grounded_input_and_condition(self):
        for text in ("The `jump` command is only accepted when `grounded == true`.",
                     "Execute `jump` only when the player is on the ground.",
                     "角色仅在落地时才允许执行 `jump`。"):
            for expand in (False,True):
                with self.subTest(text=text,expand=expand):
                    self.assertIn("platform_jump",self.reader.read(text,expand)["loops"])

    def test_action_precondition_and_state_change(self):
        for text in ("| `forage` | food is present | hunger -> 0 |",
                     "| `collect_food` | 完成采集 | 饥饿值降低 |"):
            with self.subTest(text=text):
                self.assertIn("survival_cycle",self.reader.read(text)["loops"])

    def test_dispatch_semantics(self):
        for text in ("| `orders` | `Map` | current assignment for each crew member |",
                     "使用 `dispatch` 给每名队员分配目的地。"):
            with self.subTest(text=text):
                self.assertIn("orders",self.reader.read(text)["loops"])

    def test_physical_threat_independent_of_prints(self):
        text = "A projectile is aimed at the dodger's position during the wind-up."
        self.assertIn("aim_evade",self.reader.read(text)["loops"])
        self.assertNotIn("aim_evade",self.reader.read("Print the current aim with `DODGE`.")["loops"])

    def test_not_technical_names_alone(self):
        examples = ["See `delay_rounds` and docs/SKILL_DATA_MODEL.md.",
                    "List: `jump` `is_on_floor == true`.",
                    "See `orders` and `unit_id`.",
                    "See `gather_food` and `hunger`.",
                    "Log `jump` only when `is_on_floor == true`.",
                    "An action reads docs/jump.md only when grounded.",
                    "Press `res://jump.gd` only when grounded.",
                    "Read `delay_rounds` and docs/SKILL_DATA_MODEL.md to end a turn.",
                    "Print `orders` for each crew member's current assignment.",
                    "See docs/跳跃/平台.md。参见 `行动_回合`。",
                    "`jump`\n\nOnly accepted while grounded.",
                    "| `gather_food` |\n| hunger -> 0 |"]
        for text in examples:
            for expand in (False,True):
                with self.subTest(text=text,expand=expand):
                    self.assertFalse(self.reader.read("## Rules\n"+text,expand)["loops"])

    def test_denials_and_suppressed_sections(self):
        for text in ("Never execute `jump` when grounded.",
                     "The `jump` command is not enabled when `is_on_floor`.",
                     "The `jump` command is only accepted when `grounded == false`.",
                     "Do not allow `jump` until the player is on the ground.",
                     "## Art\nExecute `jump` only when grounded.",
                     "## Rules\n```text\nExecute `jump` only when grounded.\n```",
                     "## Core Gameplay\n不允许在落地时执行 `jump`。",
                     "## Rules\nTODO: Execute `jump` only when grounded."):
            with self.subTest(text=text):
                self.assertNotIn("platform_jump",self.reader.read(text)["loops"])

    def test_hard_gaps_are_not_repaired_by_context(self):
        t = "Execute `jump` only when grounded.\n## Technical\nRequires networked multiplayer."
        out = self.reader.read(t)
        self.assertIn("network_authority",out["gaps"])
        self.assertFalse(out["pairings"])
        self.assertFalse(out["h2_eligible"])
        self.assertTrue(all(not p["initialize"] for p in out["suggestions"]))

    def test_preserves_prior_and_uses_controlled_guide_links(self):
        t = "A puzzle.\n| `orders` | current order for each crew member |"
        p = self.reader.read(t)
        trace = p["document"]["context"]
        self.assertIn("orders",p["loops"])
        self.assertEqual(p["loops"][:len(trace["prior_loops"])],trace["prior_loops"])
        self.assertEqual(p["guides"][:len(trace["prior_guides"])],trace["prior_guides"])
        t = "| `orders` | current assignment for each crew member |"
        a = self.reader.read(t)
        self.assertIn("strategy",a["guides"])
        self.assertIn("rts",a["guides"])
        self.assertEqual(a["guide_refs"],{g:self.data["guides"][g]["ref"] for g in a["guides"]})
        self.assertEqual(a["retrieval"]["needs_clarification"],True)

    def test_evidence_and_composition(self):
        text = "# Game\r\n## Controls\r\nExecute `jump` only when grounded.\n"
        a = self.reader.read(text)
        self.assertEqual(a["presentation"]["version"],"1.5.2")
        self.assertFalse(a["h2_eligible"])
        entry = a["document"]["context"]["added"]["platform_jump"]
        marker = entry["identifiers"][0]
        self.assertEqual(text[marker["start"]:marker["end"]],"`jump`")
        self.assertEqual(a["evidence"]["platform_jump"],entry["evidence"])
        for ev in entry["evidence"]:
            self.assertTrue(text.startswith(ev["term"],ev["offset"]))
        self.assertEqual([s["root"] for s in a["suggestions"]],[a["references"][k] for k in a["loops"]])
        for pair in a["pairings"]:
            self.assertEqual(pair,proposal(self.data,pair["request"]))

    def test_no_reordering_or_overflow(self):
        t = "A rhythm, puzzle and memory game.\n## Controls\nJump between platforms.\n"
        x = self.reader.read(t+"Press `dash` to avoid incoming fire.\nExecute `jump` only when grounded.")
        trace = x["document"]["context"]
        self.assertEqual(len(trace["prior_loops"]),3)
        self.assertEqual(trace["reason"],"full")
        self.assertEqual(trace["prior_loops"],x["loops"])
        self.assertFalse(trace["added"])

    def test_conflicting_and_unambiguous_context_variants(self):
        action = "| `gather_food` | hunger -> 0 |"
        a = self.reader.read("## Rules\nOpen world and node map.\n"+action)
        self.assertNotIn("survival_cycle",a["document"]["context"]["added"])
        self.assertTrue(a["document"]["withheld"] or a["ambiguous"] or a["gaps"])
        b = self.reader.read("## Art\nOpen world.\n## Rules\nNode map.\n"+action)
        self.assertIn("survival_cycle",b["loops"])
        self.assertEqual(b["references"]["survival_cycle"],b["selected_variants"]["survival_cycle"])
        self.assertIn(b["references"]["survival_cycle"],b["conditions"])

    def test_no_implied_command_from_lists(self):
        for t in ("See `Weapon`, `Reload`, `Ammo`.",
                  "Migrate docs/reload.md to refill the magazine.",
                  "Use `delay_rounds` and docs/SKILL_DATA_MODEL.md.",
                  "A table: `jump` | `floor`",
                  "Only when grounded.\n`jump`",
                  "The `attack` command spends action points.\nNext enemy turn.",
                  "`reload`" + " . " + "Refill the magazine.",
                  "`jump`" + " notes"*44 + "Press only when grounded."):
            with self.subTest(t=t):
                self.assertFalse(self.reader.read(t)["document"]["context"]["added"])

    def test_localized_proof_of_resource_changes(self):
        for key,t in (("ranged","Use `reload` to replenish ammunition."),
                      ("ranged","执行 `reload` 时补充弹药。"),
                      ("turn_combat","Use `cast_spell` to spend action points during your turn."),
                      ("aim_evade","使用 `dash` 避开飞弹。")):
            with self.subTest(key=key,t=t):
                self.assertIn(key,self.reader.read(t)["loops"])

    def test_versioned_data_validation(self):
        from local_kb.context_source import validate
        rule = self.data["context_rules"][0]
        support = next(k for k,v in self.data["items"].items() if v["role"]!="loop")
        for patch_data in (dict(groups=[["one"]]), dict(key=support),
                           dict(commands=["one","one"]),dict(conditions=rule["commands"])):
            with self.assertRaises(ValueError):
                validate(self.data,[dict(rule,**patch_data)])
        original = Path.read_bytes
        def changed(p):
            self.assertFalse({"artifacts","logs","assessments"} & set(p.parts))
            data = original(p)
            return data+b" " if p.name=="rules.json" and p.parent.name=="context" else data
        with patch.object(Path,"read_bytes",changed):
            with self.assertRaisesRegex(ValueError,"candidate data drift"):
                context()

    def test_cli_frozen_and_current(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"level.md"
            p.write_bytes(b"\xef\xbb\xbf## Rules\r\nExecute `jump` only when grounded.")
            def issue(*args):
                q = cli(*args,root=None,script="mechanic_retrieve.py")
                self.assertEqual(q.returncode,0,q.stderr)
                return parse(q.stdout)
            now = issue("--edition","1.5.2","infer",str(p))
            self.assertEqual(now["inference_version"],"1.5.2")
            self.assertEqual(now["inference_sha256"],self.data["inference_sha256"])
            self.assertIn("platform_jump",now["loops"])
            before = issue("--edition","1.5.1","infer",str(p))
            self.assertEqual(before["inference_version"],"1.5.1")
            self.assertNotIn("platform_jump",before["loops"])
            self.assertEqual(now,issue("--edition","1.5.2","review",str(p),"--expand"))
            self.assertFalse(now["h2_eligible"])
