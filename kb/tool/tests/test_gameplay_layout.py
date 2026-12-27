"""Document segmentation and ambiguous cues. ADR-0062."""
import unittest
from local_kb.gameplay_reader import Reader
from local_kb.gameplay_source import parsing


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(parsing())

    def test_numbered_cue_is_not_a_section(self):
        gdd = ("## Player actions\r\n1. **Visual**: flash\r\n2. **Audio**: cue\r\n"
               "3. **Timing Window**: within 0.8-2.0 seconds, click to strike.\r\n")
        for ex in (False,True):
            out = self.reader.read(gdd,ex)
            self.assertIn("timing",out["loops"])
            self.assertNotIn("beat_window",out["loops"])
            for e in out["document"]["promoted"]["timing"]["evidence"]:
                self.assertTrue(gdd.startswith(e["term"],e["offset"]))

    def test_real_audio_section_is_not_gameplay(self):
        t = "## Audio\nPress within the timing window.\n## Rules\nWatch the clouds."
        self.assertNotIn("timing",self.reader.read(t)["loops"])

    def test_headers_and_tempo(self):
        cases = [("## 核心循环与一局节奏\n玩家在月初安排活动。","beat_window"),
                 ("## UI\n| Node | Min hit box | Notes |\n|---|---|---|\n| X | 40 | ok |","beat_window"),
                 ("## 命名\n| 记忆点 | 便于传播 |","recall"),
                 ("升级电源后增加了硬件约束。","constraints"),
                 ("| Rhythm | matching fish behavior through reeling |","beat_window"),
                 ("A fish jumps out of the water at the surface.","platform_jump")]
        for text,wrong in cases:
            with self.subTest(text=text):
                self.assertNotIn(wrong,self.reader.read(text)["loops"])

    def test_secondary_is_not_the_main_activity(self):
        t = "## 核心循环\n主玩法是推理。\n| 塔防 | 事件小游戏 |\n"
        out = self.reader.read(t)
        self.assertIn("deduction",out["loops"])
        self.assertNotIn("waves",out["loops"])

    def test_real_music_and_constraints(self):
        for t,k in [("Tap notes on the beat to match the music.","beat_window"),
                    ("按照音乐节拍点击音符。","beat_window"),
                    ("解开拼图，满足盘面约束。","constraints"),
                    ("在计时结束前记住并还原图案序列。","recall")]:
            with self.subTest(t=t):
                self.assertIn(k,self.reader.read(t)["loops"])

    def test_context_over_single_words(self):
        for text,key in [("关卡的节奏由玩家自由控制。","beat_window"),
                         ("安排一天的节奏，节奏随进度加快。","beat_window"),
                         ("Match the rhythm of a fish while reeling.","beat_window"),
                         ("系统受硬件和功耗约束。","constraints"),
                         ("## 事件玩法\n塔防小游戏。\n## 核心玩法\n通过推理寻找嫌疑人。","waves")]:
            with self.subTest(text=text):
                self.assertNotIn(key,self.reader.read(text)["loops"])

    def test_independent_music_and_decimal_timing(self):
        for text,expected in [("A rhythm game. Hit notes on the beat.","beat_window"),
                              ("节奏游戏：按照谱面击鼓。","beat_window"),
                              ("Tap after 35.5% within the timing window.","timing")]:
            with self.subTest(text=text):
                self.assertIn(expected,self.reader.read(text)["loops"])

    def test_evidence_must_remain_local(self):
        s = "## Core Gameplay\nSee `delay_rounds` and docs/SKILL_DATA_MODEL.md."
        for t in (s,"## Story\n"+"Story.\n"*1800+s):
            for expand in (True,False):
                x = self.reader.read(t,expand)
                self.assertFalse(x["loops"] or x["guides"])
                self.assertEqual(x["presentation"]["version"],"1.5.3")

    def test_suppressed_network_requirement_stops_hybrid_before_scoring(self):
        from local_kb.chain_reader import Reader as Next
        from local_kb.chain_source import chains
        hidden = "\n## Technical\nRequires networked multiplayer."
        cue = "Choose your equipment, draw cards and play each hand."
        for reader in (self.reader,Next(chains())):
            for prefix in ("A puzzle game. ",""):
                t = prefix+cue+hidden
                with self.subTest(edition=reader.data["inference_version"],prefix=prefix):
                    expanded,plain = reader.read(t),reader.read(t,False)
                    self.assertIn("network_authority",expanded["gaps"])
                    self.assertFalse(expanded["hybrid"]["added"])
                    self.assertEqual(plain["loops"],expanded["loops"])
                    self.assertEqual(plain["guides"],expanded["guides"])
                    self.assertFalse(expanded["pairings"])
                    self.assertFalse(expanded["h2_eligible"])
                    self.assertFalse(any(p["initialize"] or p["settlement"] or p["destroy"]
                                         for p in expanded["suggestions"]))
