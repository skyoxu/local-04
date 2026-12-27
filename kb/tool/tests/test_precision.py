"""Precision, technical identifiers and action context. ADR-0060."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from .support import cli, parse
else:
    from support import cli, parse

from local_kb.precision import Reader
from local_kb.precision_source import precision
from local_kb.pairing import proposal


class PrecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = precision()
        cls.reader = Reader(cls.data)

    def test_technical_only_false_positives(self):
        for tail in ("See `delay_rounds` and docs/SKILL_DATA_MODEL.md.",
                     "See delay_rounds and SKILL_DATA_MODEL.",
                     "See `rounds` and `skill`.",
                     "See ``rounds`` and ``skill``.",
                     "See docs/rounds/skill.md or res://data/jump/platform.tres",
                     "C:\\models\\turn\\attack.gd",
                     "[Read the manual](https://docs.example/turn/skill)",
                     "See [table](other/rounds/skill.md#data).",
                     "report (turn.attack) and player.turn.skill()",
                     "Read rounds-skill.json and jump-platform.md.",
                     "Open docs/回合/技能.md and `回合_技能`.",
                     "jump_over_platform and shoot_arrows"):
            for expanded in (False, True):
                with self.subTest(tail=tail, expanded=expanded):
                    a = self.reader.read("## Core Gameplay\n"+tail, expanded)
                    self.assertEqual(a["loops"], [])
                    self.assertEqual(a["document"]["prior_loops"], [])
                    self.assertFalse(a["pairings"])

    def test_late_identifier_in_both_views(self):
        text = ("## Art\n"+"Notes.\n"*1200+"## Rules\n"
                "Check delay_rounds and docs/SKILL_DATA_MODEL.md.")
        for ex in (False, True):
            a = self.reader.read(text,ex)
            self.assertFalse(a["loops"])

    def test_real_actions_keep_offsets(self):
        text = ("# Concept\r\n## Core gameplay\r\nUse `action_id` to **jump** over a gap.\r\n"
                "Refer to docs/rounds/skill.md.\r\n")
        for ex in (False, True):
            a = self.reader.read(text,ex)
            self.assertEqual(a["loops"],["platform_jump"])
            self.assertEqual(a["document"]["scanned"],len(text))
            hit = a["document"]["promoted"]["platform_jump"]
            for e in hit["evidence"]:
                self.assertTrue(text.startswith(e["term"],e["offset"]))
                self.assertEqual(e["offset"],text.index(e["term"]))

    def test_prose_is_not_a_filename(self):
        for phrase,key in (("Use a skill each round.", "turn_combat"),
                           ("[Jump over a gap](docs/movement.md)", "platform_jump"),
                           ("_Jump_ over a gap.", "platform_jump"),
                           ("Jump/leap between platforms.", "platform_jump"),
                           ("Move a unit on the grid each turn.", "tactics"),
                           ("每回合移动一个格子。", "tactics")):
            with self.subTest(phrase=phrase):
                self.assertIn(key,self.reader.read("## Core gameplay\n"+phrase)["loops"])

    def test_explicit_loop_over_repeated_controls(self):
        lead = "## Controls\nDrive the car.\nSteer the car.\nBrake the truck.\n"
        core = "## Core loop\nDeliver cargo to the warehouse to earn points."
        for text in (lead+core,core+"\n"+lead):
            self.assertEqual(self.reader.read(text)["loops"][0], "logistics")
        self.assertEqual(self.reader.read(lead)["loops"][0], "vehicle")

    def test_core_action_and_local_control_in_chinese(self):
        text = ("## 核心循环\n### 操作映射\n驾驶载具。\n驾驶车辆。\n操控载具。\n"
                "### 结算规则\n把货物卸到仓库完成交付并获得奖励。")
        a = self.reader.read(text)
        self.assertEqual(a["loops"][0],"logistics")
        self.assertIn("vehicle",a["loops"])

    def test_gap_policy_and_no_h2(self):
        base = "## Gameplay\nJump between platforms.\n## Technical\n"
        for suffix in ("Requires networked multiplayer.","Requires `networked multiplayer`."):
            x = self.reader.read(base+suffix)
            self.assertIn("network_authority",x["gaps"])
            self.assertFalse(x["pairings"])
            self.assertFalse(x["h2_eligible"])
            self.assertTrue(x["presentation"]["confirmation_required"])
            for d in x["suggestions"]:
                self.assertFalse(d["settlement"] or d["initialize"] or d["destroy"])

    def test_ambiguity_and_negation(self):
        for text in ("## Core gameplay\nDo not jump between platforms.",
                     "## Story\nDrive the car.\n## Input\n`jump_platform`",
                     "## Core gameplay\n```md\nJump between platforms.\n```"):
            self.assertFalse(self.reader.read(text)["loops"])
        x = self.reader.read("## Goals\nDefend against waves with free aim and a path network.")
        self.assertNotIn("waves",x["references"])
        self.assertFalse(x["pairings"])

    def test_non_ascii_filenames_and_labels(self):
        for marker in ("docs/移动/回合/格子.md","资料/跳跃/平台.md","跳跃_平台",
                       "docs/选择/对话/结局.md","[说明](docs/移动/回合/格子.md)"):
            with self.subTest(path=marker):
                x = self.reader.read("## 核心玩法\n参考 "+marker+"。")
                self.assertFalse(x["loops"])
                self.assertFalse(x["guides"])
        x = self.reader.read("## 核心玩法\n见 docs/跳跃/平台.md。每回合移动一个棋格。")
        self.assertEqual(x["loops"],["tactics"])

    def test_trace_only_marks_technical_spans(self):
        tail = "## Controls\r\n[Jump across a gap](docs/status.md) or open `game_mode`."
        x = self.reader.read(tail)
        spans = x["presentation"]["masked"]
        self.assertEqual([tail[s["start"]:s["end"]] for s in spans if s["reason"]=="technical"],
                         ["(docs/status.md)","`game_mode`"])
        self.assertEqual(x["loops"],["platform_jump"])
        self.assertEqual(x["document"]["weighting"]["platform_jump"]["role"],"control")

    def test_explicit_pitch_before_skill_table(self):
        t = ("## 游戏概述\n一句话玩法：在网格上移动单位，每回合只能行动一次。\n"
             "## 核心玩法\n### 技能系统\n| 武器 | 射击目标后结算 |\n"
             "| 武器 | 攻击范围内的目标并射击 |\n## 数据\n配置 `delay_rounds`，参考 docs/SKILL_DATA_MODEL.md。")
        x = self.reader.read(t)
        self.assertNotIn("turn_combat",x["document"]["promoted"])
        self.assertIn("tactics",x["loops"])
        self.assertEqual(x["document"]["weighting"]["ranged"]["role"],"detail")

    def test_edition_and_replay(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"gdd.txt"
            p.write_bytes(b"\xef\xbb\xbf## Core Gameplay\r\nSee `delay_rounds` and docs/SKILL_DATA_MODEL.md.")
            def issue(*args,script="mechanic_search.py"):
                return cli(*args,root=None,script=script)
            fresh = issue("infer",str(p))
            self.assertEqual(fresh.returncode,0,fresh.stderr)
            result = parse(fresh.stdout)
            self.assertFalse(result["loops"])
            self.assertEqual(result["inference_version"],"1.5.1")
            self.assertEqual(result["presentation"]["version"],"1.5.1")
            self.assertEqual(result["inference_sha256"],self.data["inference_sha256"])
            legacy = issue("--edition","1.5.0","infer",str(p))
            self.assertEqual(legacy.returncode,0,legacy.stderr)
            self.assertIn("turn_combat",parse(legacy.stdout)["loops"])
            self.assertEqual(issue("infer",str(p),script="mechanic_document.py").stdout,legacy.stdout)
            p.write_bytes(b"xyz\x00")
            self.assertNotEqual(issue("review",str(p)).returncode,0)

    def test_frozen_data_and_local_only(self):
        original = Path.read_bytes
        def drift(path):
            self.assertFalse({"logs","artifacts","assessments"} & set(path.parts))
            blob = original(path)
            return blob+b" " if path.parent.name=="precision" and path.name=="actions.json" else blob
        with patch.object(Path,"read_bytes",drift):
            with self.assertRaisesRegex(ValueError,"data drift"):
                precision()

    def test_rebuild_versioned_pairs(self):
        x = self.reader.read("## Core gameplay\nJump over a gap and shoot arrows at targets.")
        for pair in x["pairings"]:
            self.assertEqual(pair,proposal(self.data,pair["request"]))
            self.assertTrue(pair["host_confirmation_required"])
        self.assertEqual([v["root"] for v in x["suggestions"]],[x["references"][k] for k in x["loops"]])
        self.assertTrue(all(self.data["items"][k]["role"]=="loop" for k in x["loops"]))

    def test_repeatable_and_bounded(self):
        with self.assertRaises(ValueError):
            self.reader.read("x"*2_000_001)
        sample = "## Rules\nExplore the map on a grid."
        first = self.reader.read(sample)
        self.reader.read("## Rules\nDrive the truck.")
        self.assertEqual(first,self.reader.read(sample))
