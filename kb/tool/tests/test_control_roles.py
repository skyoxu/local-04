"""Keep players, bystanders and scorekeepers distinct. ADR-0063."""
import unittest

from local_kb.chain_source import chains
from local_kb.chain_reader import Reader as Before
from local_kb.role_reader import Reader
from local_kb.role_source import roles


class AgencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(roles())

    def test_scorekeeper_is_not_a_sports_match(self):
        for text in ("裁判AI判定攻击结果，计算伤害。", "用手闪避激光，记分员显示实时比分。"):
            for expand in (True,False):
                out = self.reader.read(text,expand)
                self.assertNotIn("match",out["loops"])
                self.assertTrue(out["document"]["roles"]["masked"])
        self.assertIn("match",self.reader.read("足球比赛阶段，裁判判罚，更新比分。")["loops"])

    def test_noun_is_not_a_placement_action(self):
        text = "The attractions are places on the map. The floor has decorative tiles."
        for expand in (True,False):
            self.assertNotIn("grid_place",self.reader.read(text,expand)["loops"])
        real = "The player places a tower on a free tile. The tile becomes occupied."
        self.assertIn("grid_place",self.reader.read(real)["loops"])

    def test_autonomous_party_does_not_accept_direct_orders(self):
        text = "Combat runs entirely automatically. The player selects heroes and watches the battle."
        for expand in (True,False):
            out = self.reader.read(text,expand)
            self.assertEqual(out["loops"][0],"auto")
            self.assertNotIn("orders",out["loops"])
            self.assertIn("auto",out["document"]["roles"]["matches"])

    def test_observers_and_invalid_objects(self):
        for t in ("Spectators select heroes for a popularity poll and watch the battle.",
                  "The player selects heroes and watches a movie. Automatic subtitles.",
                  "玩家在菜单选择武将头像，打开自动播放的战斗录像。",
                  "Enemy AI issues orders to units. The player observes a replay.",
                  "A player does not select heroes. The battle plays automatically.",
                  "## Technical\nPlayer selects heroes and watches the fight run automatically."):
            out = self.reader.read(t)
            self.assertFalse(out["document"]["roles"]["matches"],t)

    def test_definite_hard_gap_precedes_new_rules(self):
        for marker,gap in [("Requires networked multiplayer.","network_authority"),
                           ("玩家戴头显躲避激光，记分员显示实时比分。","vr")]:
            text = "The player selects heroes and watches the battle run automatically.\n"+marker
            x = self.reader.read(text)
            self.assertIn(gap,x["gaps"])
            self.assertFalse(x["document"]["roles"]["matches"])
            self.assertFalse(x["hybrid"].get("added") or x["pairings"] or x["h2_eligible"])
            self.assertFalse(any(p["initialize"] or p["settlement"] or p["destroy"]
                                 for p in x["suggestions"]))

    def test_old_version_stays_pinned(self):
        text = "裁判AI判定攻击结果，计算伤害。"
        x = Before(chains()).read(text)
        self.assertIn("match",x["loops"])
        self.assertEqual(x["presentation"]["version"],"1.6.0")
        self.assertNotIn("roles",x["document"])

    def test_automatic_interface_is_not_automatic_combat(self):
        for text in ("The player selects heroes before battle. Auto-save runs every turn.",
                     "玩家选择英雄战斗，开启自动保存。",
                     "You select heroes before battle. Camera zoom adjusts automatically."):
            x = self.reader.read(text)
            self.assertNotIn("auto",x["document"]["roles"]["matches"],text)
            self.assertNotIn("auto",x["loops"],text)
            self.assertNotIn("orders",x["loops"],text)

    def test_chinese_online_play_blocks_suggestions(self):
        for label in ("多人在线","在线多人","多人联机"):
            text = "## 核心玩法\n玩家从手牌出牌，结算伤害。\n## 技术\n首版支持"+label+"对战。"
            for expand in (False,True):
                with self.subTest(label=label,expand=expand):
                    x = self.reader.read(text,expand)
                    self.assertIn("network_authority",x["gaps"])
                    self.assertFalse(x.get("hybrid",{}).get("added") or x["pairings"])
                    self.assertFalse(x["document"]["roles"]["matches"])
                    self.assertFalse(any(p["initialize"] or p["settlement"] or p["destroy"]
                                         for p in x["suggestions"]))

    def test_do_not_infer_live_network_from_unrelated_phrases(self):
        for phrase in ("不支持多人在线。","配置双联机枪。","暂不支持在线多人。","远期计划支持多人联机。"):
            x = self.reader.read("## 核心玩法\n玩家从手牌出牌，结算伤害。\n"+phrase)
            self.assertNotIn("network_authority",x["gaps"])
