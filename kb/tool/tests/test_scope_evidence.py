"""Regression cases for scoped evidence. ADR-0064."""
import unittest

from local_kb.scope_reader import Reader
from local_kb.scope_source import scope


class TestMechanicEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(scope())

    def matches(self,text):
        return self.reader.read("# Core gameplay\n"+text)["document"]["roles"]["matches"]

    def test_pairs(self):
        examples = {
            "run_build": ("\u6bcf\u6b21\u5347\u7ea7\u9009\u62e9\u4e00\u4e2a\u5f3a\u5316\uff0c\u6784\u6210\u672c\u5c40\u6d41\u6d3e\u3002",
                          "On each level-up choose a weapon upgrade for this run."),
            "vehicle": ("\u9a7e\u9a76\u88c5\u7532\u8f7d\u5177\uff0c\u51fb\u9000\u5b88\u519b\uff0c\u91c7\u96c6\u77ff\u77f3\u3002","Pilot your spaceship and collect ore."),
            "production": ("\u79bb\u7ebf\u6316\u77ff\u901f\u7387\u6309\u6bcf\u79d2\u83b7\u5f97\u7684\u91d1\u5e01\u8ba1\u7b97\u3002","Idle miners generate ore every hour."),
            "risk_bank": ("\u8fd4\u56de\u57fa\u5730\u4e0a\u4ea4\u8d44\u6e90\uff0c\u7ee7\u7eed\u6df1\u5165\u5219\u5192\u9669\u4e22\u5931\u6218\u5229\u54c1\u3002",
                          "Extract to keep loot or push deeper and risk losing it."),
            "typing": ("\u6253\u5b57\u6311\u6218\u4e2d\u6b63\u786e\u8f93\u5165\u76ee\u6807\u5b57\u7b26\u53ef\u4ee5\u5145\u80fd\u3002",
                       "Type the correct letters to destroy enemies."),
            "waves": ("\u7b54\u9898\u83b7\u5f97\u8d44\u6e90\uff0c\u5efa\u9020\u9632\u5fa1\u5854\u62b5\u5fa1\u654c\u4eba\u3002",
                      "Answer questions for gold to build towers and defend against enemies.")}
        for key,texts in examples.items():
            for text in texts:
                with self.subTest(text=text):
                    self.assertIn(key,self.matches(text))

    def test_noise(self):
        for key,text in [
                ("run_build","Permanent shop upgrades only. Choose a weapon."),
                ("vehicle","The trailer shows the pilot collecting ore from a ship."),
                ("production","Offline play. An idle miner portrait in the menu."),
                ("typing","Type a name in the account settings. Correct letters are highlighted."),
                ("risk_bank","Return home to collect your mail. Risk appears in an unrelated note."),
                ("waves","\u7b54\u9898\u83b7\u5f97\u8d44\u6e90\u3002\n## \u5176\u4ed6\u73a9\u6cd5\n\u9632\u5fa1\u5854\u62b5\u5fa1\u654c\u4eba\u3002"),
                ("waves","\u4e0d\u652f\u6301\u7b54\u9898\u83b7\u5f97\u8d44\u6e90\u5efa\u8bbe\u9632\u5fa1\u5854\u62b5\u5fa1\u654c\u4eba\u3002")]:
            with self.subTest(text=text):
                self.assertNotIn(key,self.matches(text))

    def test_branch_prose(self):
        body = ("A. \u8fd4\u56de \u2192 \u4e0a\u4ea4 \u2192 \u83b7\u5f97\u5956\u52b1\nB. \u7ee7\u7eed\u6df1\u5165 \u2192 \u98ce\u9669\u589e\u52a0 \u2192 \u53ef\u80fd\u6b7b\u4ea1")
        self.assertIn("risk_bank",self.matches("```\n"+body+"\n```"))
        self.assertNotIn("risk_bank",self.matches("```python\n"+body+"\n```"))
        self.assertNotIn("risk_bank",self.matches("```\n"+body.replace("\n","\n\n")+"\n```"))

    def test_temporary_gain(self):
        text = "Players can unlock upgrades for spells, but these are not permanent."
        self.assertIn("run_build",self.matches(text))
        self.assertNotIn("run_build",self.matches("Players cannot unlock upgrades for spells."))
