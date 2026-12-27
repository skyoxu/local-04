"""Evidence chains and refusal to join unrelated passages. ADR-0062."""
import unittest
from local_kb.chain_reader import Reader
from local_kb.chain_source import chains


class ChainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(chains())

    def test_positive(self):
        samples = [
            ("Inspect the visitor's statement. A discrepancy increases suspicion.","deduction"),
            ("检查访客的回答，若有矛盾就提高嫌疑值。","deduction"),
            ("每月重置精力。不同任务消耗的精力不同。","allocation"),
            ("Each turn, reset energy. Spend it on an action.","allocation"),
            ("When the bobber moves, click within two seconds. Miss and the fish escapes.","timing"),
            ("机器每秒产生3金币。","production"),
            ("Each second, the generator produces coins.","production"),
            ("以动态定价转卖二手设备获得利润。","market"),
            ("Resell equipment at a dynamic price.","market"),
            ("在地图上移动到相邻地块即可揭开迷雾。","grid_explore"),
            ("Choose an empty tile for the workshop. Pay the cost.","grid_place"),
            ("如果声望足够，选择不同选项开启路线。","branch_choice")]
        for text,key in samples:
            with self.subTest(text=text):
                out = self.reader.read(text)
                self.assertIn(key,out["loops"])
                self.assertIn(key,out["document"]["chains"]["matches"])
                self.assertFalse(out["h2_eligible"])

    def test_table_and_text_flow(self):
        for text in ("## Rules\n| Cycle | Effect |\n|---|---|\n| Each turn | Reset energy |\n"
                     "| Task | Spend energy |",
                     "## 核心循环\n```text\n每月精力重置 → 选择行动 → 消耗精力 → 结算\n```"):
            with self.subTest(text=text):
                self.assertIn("allocation",self.reader.read(text)["loops"])

    def test_limits(self):
        examples = [
            "Each round reset energy. Skip the next task. Spend on cosmetics.",
            "Each round reset energy.\n## Art\nSpend it on a task.",
            "Each round reset energy.\n\nSpend it on a task.",
            "Each round reset energy. "+("Others. "*80)+"Spend it on a task.",
            "Do not reset energy each round or spend it on tasks.",
            "TODO: Each turn reset energy. Spend energy on tasks.",
            "## Rules\n```python\n# 每月精力重置 → 选择行动 → 消耗精力 → 结算\n```",
            "## Rules\n```\nprint('每月重置精力 → 行动消耗精力 → 结算')\n```",
            "## Core loop\nSee `delay_rounds` and docs/SKILL_DATA_MODEL.md.",
            "## Technical\nEach turn restore energy. Spend energy on tasks."]
        for text in examples:
            with self.subTest(text=text):
                x = self.reader.read(text)
                self.assertFalse(x["document"].get("chains",{}).get("matches"))

    def test_fixed_site_is_a_review_question(self):
        t = "Gather wood. Deposit the wood. Upgrade the camp at the fixed pad."
        x = self.reader.read(t)
        self.assertNotIn("grid_place",x["loops"])
        self.assertIn("settlement",x["document"]["chains"]["review_only"])
        self.assertTrue(x["retrieval"]["needs_clarification"])

    def test_shared_noun_and_bridge(self):
        t = ("Gather wood from the forest.\nCarry wood back.\n"
             "Deposit wood at the storehouse. Tap a building to upgrade. Never spend twice.")
        x = self.reader.read(t)
        hit = x["document"]["chains"]["review_only"]["settlement"]
        self.assertEqual({"building","upgrade"},
            {e["term"] for e in hit["evidence"] if e["slot"] in ("building","growth")})
        self.assertIn("confirm_site_choice",x["retrieval"]["questions"])
        self.assertFalse(self.reader.read(t.replace("Carry wood back.","Read the lore."))[
                         "document"]["chains"]["review_only"])

    def test_hard_gaps_have_priority(self):
        t = "Every turn, reset energy. Spend energy on actions.\nRequires networked multiplayer."
        x = self.reader.read(t)
        self.assertIn("network_authority",x["gaps"])
        self.assertFalse(x["pairings"])
        self.assertFalse(x["document"].get("chains",{}).get("matches"))
        self.assertFalse(x["h2_eligible"])

    def test_full_evidence_coordinates(self):
        t = "# Title\r\n## Core Loop\r\nEach turn, reset energy. Spend it on tasks."
        for expand in (False,True):
            x = self.reader.read(t,expand)
            hit = x["document"]["chains"]["matches"]["allocation"]
            self.assertEqual(len(hit["evidence"]),5)
            for ev in hit["evidence"]:
                self.assertTrue(t.startswith(ev["term"],ev["offset"]))
                self.assertGreaterEqual(ev["offset"],hit["start"])
                self.assertLess(ev["offset"],hit["end"])
            self.assertEqual(x["presentation"]["version"],"1.6.0")

    def test_real_negatives_are_not_chains(self):
        for text in ("This is a hardware constraint.",
                     "The tempo of the story changes every month.",
                     "Each turn spend `energy` to reset `tasks`.",
                     "Do not spend energy on tasks each turn. Reset the inventory.",
                     "Choose a workshop and pay the cost at a fixed slot on an empty tile."):
            with self.subTest(t=text):
                self.assertFalse(self.reader.read(text)["document"]["chains"]["matches"])

    def test_schema_and_guard(self):
        from local_kb.chain_source import validate
        from unittest.mock import patch
        from pathlib import Path
        rule = self.reader.data["chain_rules"][0]
        for change in (dict(slots=rule["slots"][:2]),dict(guide="unknown"),
                       dict(key="fishing"),dict(review_only=1),
                       dict(slots=rule["slots"]*2),dict(extra="x")):
            with self.assertRaises(ValueError):
                validate(self.reader.data,[dict(rule,**change)])
        raw = Path.read_bytes
        def tamper(path):
            self.assertFalse(set(path.parts) & {"logs","assessments","artifacts"})
            content = raw(path)
            return content+b" " if path.parent.name=="chains" and path.name=="rules.json" else content
        with patch.object(Path,"read_bytes",tamper):
            with self.assertRaisesRegex(ValueError,"candidate data drift"):
                chains()

    def test_pinned_cli(self):
        from .support import cli,parse
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            p = Path(folder)/"test.md"
            p.write_bytes(b"Each turn reset energy. Spend energy on tasks.")
            def read(*args):
                response = cli(*args,"infer",str(p),root=None,script="mechanic_retrieve.py")
                self.assertEqual(response.returncode,0,response.stderr)
                return parse(response.stdout)
            current = read()
            self.assertEqual(current,read("--edition","1.6.0"))
            self.assertIn("allocation",current["document"]["chains"]["matches"])
            for edition in ("1.5.2","1.5.3"):
                old = read("--edition",edition)
                self.assertEqual(old["inference_version"],edition)
                self.assertNotIn("chains",old["document"])
