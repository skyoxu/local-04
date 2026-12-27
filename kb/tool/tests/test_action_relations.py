"""Relation-level regression cases for control-aware retrieval. ADR-0063."""
import unittest
from copy import deepcopy

from local_kb.role_reader import Reader
from local_kb.role_source import roles,validate


class RelationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = roles()
        cls.reader = Reader(cls.data)

    def check_case(self,key,*texts):
        for text in texts:
            for expanded in (False,True):
                with self.subTest(key=key,text=text,expanded=expanded):
                    out = self.reader.read(text,expanded)
                    self.assertIn(key,out["loops"])
                    hit = out["document"]["roles"]["matches"][key]
                    self.assertIn(hit["agency"],("system","player","shared"))
                    self.assertGreaterEqual(len(hit["evidence"]),3)
                    for point in hit["evidence"]:
                        self.assertTrue(text.startswith(point["term"],point["offset"]))
                    self.assertFalse(out["h2_eligible"])

    def test_card(self):
        self.check_case("card_battle","玩家从手牌出牌，结算伤害。","Play a card from your hand to deal damage.",
                        "出牌后自动检测最佳牌型并得分。")

    def test_party(self):
        self.check_case("auto","部署英雄后自动战斗，玩家等待结果。","Deploy heroes. They fight automatically.")

    def test_orders(self):
        self.check_case("orders","选择部队，命令士兵移动到目标。","Select units and issue orders to move to the waypoint.")
        self.check_case("turn_combat","回合制策略。\n玩家调度军队。\n自动结算阶段执行战斗结算。")

    def test_budget(self):
        self.check_case("allocation","每周玩家选择任务，消耗精力。","Each month choose activities and spend energy.")

    def test_route(self):
        self.check_case("route","玩家选择路线，沿航点前往目标星系。","Survey the map, then jump to the next destination.")

    def test_layers(self):
        self.check_case("excavation","使用钻头在不同深度采样，取出地层样本。","Drill to the specified depth and extract a sample.")

    def test_separation(self):
        for bad in ("Play a card.\n## Technical\nDraw the hand and deal damage.",
                    "选中敌军。\n\n命令士兵去目标。","## Controls\nEach month choose activities.\n\nSpend energy.",
                    "## Core loop\n```python\nselect units and issue orders to move to a waypoint\n```",
                    "Monthly report: energy and money.\n## Sound\nChoose activities to spend energy.",
                    "对手从手牌出牌，结算伤害。","Drill to the specified depth without collecting a sample.",
                    "Survey "+"x"*260+" and jump to the next destination."):
            z = self.reader.read(bad)["document"]["roles"]
            self.assertFalse(z["matches"],bad)

    def test_relationship_contract(self):
        for field,value in (("links",[]),("agency","nobody"),("links",[["ghost","party",5]]),
                            ("links",[["prepare","party",True]]),("question","confirm_mechanism")):
            row = deepcopy(self.data["role_rules"][0])
            row[field] = value
            with self.assertRaises(ValueError):
                validate(self.data,[row])
