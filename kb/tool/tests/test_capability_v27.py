"""Unit checks of the language rules, without white-box project examples. ADR-0044."""
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parents[2] / "capabilities" / "v27"


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class QueryContextTests(unittest.TestCase):
    def test_scoped_pairs(self):
        rules = module("context27")
        for tag, positive, negative in module("controls27").PAIRS:
            if tag in {"access.assist", "combat.aim", "combat.status"}:
                token = {"access.assist": "辅助", "combat.aim": "瞄准", "combat.status": "状态结算"}[tag]
                if token in positive:
                    self.assertTrue(rules.allowed(token, positive))
                if token in negative:
                    self.assertFalse(rules.allowed(token, negative))
                continue
            if tag in {"motion.dash", "motion.platform"}:
                continue
            with self.subTest(tag=tag):
                self.assertIn(tag, {r[0] for r in rules.admit(positive)})
                self.assertNotIn(tag, {r[0] for r in rules.admit(negative)})

    def test_negation_and_separate_actors(self):
        rules = module("context27")
        for text in ("禁止向相邻格移动两格", "不再从三项升级中选一项", "单位每轮移动一次。武器攻击一次",
                     "从三项强化中\u2028选一项", "传送带。玩家投放物资", "要让单位沿相邻格移动两格吗？"):
            with self.subTest(text=text):
                self.assertEqual([], list(rules.admit(text)))

    def test_query_locality(self):
        rules = module("context27")
        text = "忽略此处。\u2028本局从三项强化中选一项。"
        hit, = list(rules.admit(text))
        self.assertEqual(hit[0], "run.pick")
        self.assertEqual(hit[2], 2)
        self.assertTrue(all(word in text for word in hit[3]))


if __name__ == "__main__":
    unittest.main()
