"""Document structure and anchored local evidence via shipped CLI. ADR-0043/44/45."""
from . import test_capability_v212 as prior


class Documents(prior.GraphEvents):
    release = "v2.13/author"
    def test_scope(self):
        chase = "The enemy chases the player."
        hidden = [
            "- QA\n  " + chase,
            "## UI\n- Caption\n---\n" + chase, "**QA:**\n" + chase, "**验收：**\n敌人追赶玩家。",
            "- QA:\n  | Rule | UI text |\n  | --- | --- |\n  | " + chase + " | info |",
            "QA:\n| UI text | Rule |\n| --- | --- |\n| caption | " + chase + " |",
            "QA:\n| Rule | Expected |\n| --- | --- |\n| " + chase + " | pass |",
            "QA:\n  Gameplay: " + chase,
            "## UI/UX\n" + chase, "## 测试与验收\n敌人追赶玩家。",
            "Tooltip: “\n" + chase + "\n”", "- QA:\n  " + chase,
            "The narrator says “\nThe player can sprint.\nIt drains stamina.\n”",
            "| ID | UI text |\n| --- | --- |\n| X | " + chase + " |",
            "| 机制 | 界面文案 |\n| --- | --- |\n| 走路 | 敌人追赶玩家。 |",
            "## QA: Combat\n" + chase, "UI\n===\n" + chase, "### 验收标准：战斗\n敌人追赶玩家。",
            "## UI\n每座炮塔独立冷却", "## UI\n### Tooltips\n" + chase,
            "## UI\n" + chase, "## Acceptance criteria\n- Jump off a wall.",
            "界面文案：敌人追赶玩家。", "### 测试用例\n敌人追赶玩家。",
            "## UI\n### Details\n" + chase, "~~~text\n" + chase + "\n~~~",
            "> " + chase, "| UI text | " + chase + " |",
            "## Gameplay\n- Tooltip: " + chase, "## QA\n\n" + chase,
            "Acceptance criteria:\n" + chase, "## UI\nSprinting drains stamina.",
            "## 测试用例\n冲刺", "## UI\nWall Jump", "## UI\n### Gameplay\n" + chase,
        ]
        rows = [hits for i in range(0, len(hidden), 32) for hits in self.query(hidden[i:i+32])]
        for text, hits in zip(hidden, rows, strict=True):
            with self.subTest(text=text):
                self.assertFalse([h["node"]["title"] for h in hits
                                  if h["comparison"]["strength"] in ("strong", "reviewed")])

    def test_resume(self):
        chase = "The enemy chases the player."
        self.expect([
            ("| Rule | UI text |\n| --- | --- |\n| " + chase + " ||", "Chase", [3]),
            ("Rule | UI text\n--- | ---\nJump off a wall | info", "Wall Jump", [3]),
            ("| Rule | UI text |\n| --- | --- |\n| " + chase + " |", "Chase", [3]),
            (chase + " Tooltip: “\nJump off a wall.\n”", "Chase", [1]),
            ("Tooltip: “\nMove.\n” " + chase, "Chase", [3]),
            ("QA:\n" + chase + "\nGameplay: " + chase, "Chase", [3]),
            ("- QA:\n  " + chase + "\n- " + chase, "Chase", [3]),
            ("Tooltip: “\n" + chase + "\n”\n" + chase, "Chase", [4]),
            ("| Rule | UI text |\n| --- | --- |\n| " + chase + " | Jump off a wall. |", "Chase", [3]),
            ("## QA\n" + chase + "\n## Gameplay\n" + chase, "Chase", [4]),
            ("# 玩法\n## 界面\n敌人追赶玩家。\n## 战斗\n敌人追赶玩家。", "Chase", [5]),
            ("## Gameplay\n- Jump off a wall.", "Wall Jump", [2]),
            ("~~~text\n" + chase + "\n~~~\n" + chase, "Chase", [4]),
            ("## Rules\n" + chase + "\n## UI\n" + chase, "Chase", [2]),
        ])

    def expect(self, cases):
        results = self.query([s for s, _, _ in cases])
        for (text, key, lines), hits in zip(cases, results, strict=True):
            with self.subTest(text=text):
                proof, = [h["comparison"] for h in hits if key in (h["node"]["title"], h["node"]["id"])
                          and h["comparison"]["strength"] == "strong"]
                self.assertEqual(proof["lines"], lines)
                self.assertEqual(proof["relation"], "related")
                self.assertTrue(proof["candidate_only"])
                for w in proof["signals"]:
                    self.assertTrue(any(w in text.splitlines()[n-1] for n in lines))
                for n in lines:
                    self.assertTrue(any(w in text.splitlines()[n-1] for w in proof["signals"]))

    def test_local(self):
        self.expect([
            ("The player can sprint.\nIt costs 0.5 stamina.", "Stamina Movement", [1, 2]),
            ("The player raises a shield.\nThis barrier absorbs 25 damage.", "Shield", [2]),
            ("The player raises a shield.\nIt absorbs 25 damage.", "Shield", [1, 2]),
            ("玩家获得护盾。\n它吸收20点伤害。", "Shield", [1, 2]),
            ("The player can sprint.\nIt drains stamina.", "Stamina Movement", [1, 2]),
            ("玩家可以冲刺。\n该动作消耗体力。", "Stamina Movement", [1, 2]),
            ("玩家可以施法。\n该动作会消耗20魔力。", "definition.g:spell-resource-meter", [1, 2]),
            ("The player casts a spell.\nIt costs 5 mana.", "definition.g:spell-resource-meter", [1, 2]),
            ("## Gameplay\n- The player can sprint.\n  This action consumes stamina.",
             "Stamina Movement", [2, 3]),
        ])

    def test_no_borrowing(self):
        first, last = "The player can sprint.", "It drains stamina."
        bad = [first + sep + last for sep in ["\n\n", "\n \n", "\n## Rules\n", " | ", "\n- ", "\n> "]]
        bad += [s + "\n" + last for s in ("The player cannot sprint.", "If you sprint.",
                                         "The player can sprint or walk.", "Sprint to the car.",
                                         "Can you sprint?", "The enemy sees you sprint.")]
        bad += ["Only while carrying the flag:\nThe player can sprint.\nIt drains stamina.",
                "The player cannot\nsprint.\nIt drains stamina.",
                "The player raises a shield.\nThis shield absorbs 0 damage.",
                "The player casts a spell.\nThis spell costs 0 mana."]
        bad += [first + "\nIt drains stamina\nunless frozen.", "玩家可以冲刺。\n该动作消耗体力\n仅当超载时。"]
        bad += ["玩家可以冲刺。\n该动作消耗０点体力。"]
        bad += [first + "\n" + " " * 100 + last]
        bad += [first + "\n" + s for s in ("The enemy drains stamina.", "It never drains stamina.",
                                            "It drains stamina unless frozen.", "It drains no stamina.",
                                            "It costs mana and the enemy drains stamina.")]
        bad += [first + "\nIt costs 0 stamina.", "玩家可以冲刺。\n该动作消耗0.00点体力。",
                "玩家获得护盾。\n它吸收0点伤害。",
                "玩家可以冲刺。\n该法术消耗体力。", "玩家可以施法。\n该移动消耗20魔力。",
                "The player casts a spell.\nThis move costs 5 mana.", first + "\nThis spell drains stamina.",
                "The player raises a shield.\nIt never absorbs 25 damage.",
                "玩家不能冲刺。\n该动作消耗体力。", "玩家可以冲刺。\n该动作不会消耗体力。",
                "玩家可以施法。\n敌人消耗20魔力。", "## UI\n" + first + "\n" + last]
        rows = [hits for i in range(0, len(bad), 32) for hits in self.query(bad[i:i+32])]
        for s, hits in zip(bad, rows, strict=True):
            with self.subTest(text=s):
                self.assertFalse([r["node"]["title"] for r in hits
                                  if r["comparison"]["strength"] == "strong"
                                  and (r["node"]["title"] in ("Stamina Movement", "Shield")
                                       or r["node"]["id"] == "definition.g:spell-resource-meter")])

    def test_ambiguous_scope_under_heading(self):
        text = ("## Gameplay\nTurrets use a shared resource pool, but their cooldown is unknown.\n"
                "The enemy chases the player.")
        for limit in (1, 10):
            for scope in ({}, {"source": "glb"}):
                reply, = self.responses([text.rpartition("\n")[0]], limit=limit, **scope)
                self.assertNotIn("task.atom_attack_cooldown", [r["node"]["id"] for r in reply["matches"]])
            result, = self.query([text], limit=limit)
            self.assertIn("Chase", [r["node"]["title"] for r in result])
            self.assertNotIn("task.atom_attack_cooldown", [r["node"]["id"] for r in result])

    def test_event_scope_in_layout(self):
        chase = "The enemy chases the player."
        bad = ["The player can sprint.\nIt drains stamina\nfrom nearby enemies, not the player.",
               "| UI text | Rule |\n| --- | --- |\n| Press A \\| " + chase + " | Walk |"]
        controls = ["Casting a spell costs 0 mana. The shield absorbs 25 damage.",
                    "Casting a spell costs 25 mana. The shield absorbs 0 damage."]
        chase_outside = "Tooltip: “\nMove.\n”. " + chase
        self.expect([("The shield absorbs 0 damage.\nThe shield absorbs 25 damage.", "Shield", [2]),
                     (controls[0], "Shield", [1]), (controls[1], "definition.g:spell-resource-meter", [1]),
                     (chase_outside, "Chase", [3])])
        for hits, key in zip(self.query(bad + controls),
                             ("Stamina Movement", "Chase", "Spell Resource Meter", "Shield"), strict=True):
            self.assertFalse([h for h in hits if h["node"]["title"] == key
                              and h["comparison"]["strength"] == "strong"])

    def test_continuation_limits(self):
        first, last = "The player can sprint.\n", "It drains stamina."
        full = first + " " * (96 - len(first + last)) + last
        self.expect([(full, "Stamina Movement", [1, 2])])
        bad = [full.replace("\n", "\n "), first + "This skill drains stamina.", "玩家可以冲刺。\n该技能消耗体力。"]
        for hits in self.query(bad):
            self.assertNotIn("Stamina Movement", [r["node"]["title"] for r in hits
                                                 if r["comparison"]["strength"] == "strong"])

    def test_reviewed_requires_full_statement(self):
        native = "背包满时不入包"
        for limit in (1, 10):
            exact, section, conflicting = self.query(
                [native, "## Rules\n" + native, native + "\n\n背包满时销毁多余物品"], limit=limit)
            self.assertEqual(exact[0]["comparison"]["strength"], "reviewed")
            for hit in section + conflicting:
                self.assertNotEqual(hit["comparison"]["strength"], "reviewed")


class EvaluationDocuments(Documents):
    release = "v2.13/evaluation"
