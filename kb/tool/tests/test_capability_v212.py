"""Released CLI regression for graph-bound event retrieval. ADR-0043, ADR-0044."""
from . import test_capability_v211 as prior


class GraphEvents(prior.NaturalTests):
    release = "v2.12/author"

    def test_condition_and_voice(self):
        self.check_pairs([
            ("Unlock the next area after defeating the boss.",
             "Unlock the next area before defeating the boss.", "Boss-Gated Progression"),
            ("击败首领后解锁下一关。", "击败首领前解锁下一关。", "Boss-Gated Progression"),
            ("The enemy chases the player.", "The enemy is chased by the player.", "Chase"),
            ("守卫追赶玩家。", "守卫被追赶玩家的怪物拦下。", "Chase"),
            ("Finish the race within 5 seconds.",
             "The timer starts 5 seconds after finishing the race.", "Timed Challenge"),
        ])

    def test_graph_roles(self):
        pairs = [
            ("反弹飞来的子弹。", "投射物的伤害降低。", "Projectile Reflection"),
            ("The enemy seeks cover behind a barricade.", "The artist sketches a cover.", "Cover Seeking"),
            ("The patrol retreats to the last known position to search.",
             "Remember the last known position of the cursor.", "Last Known Position Search"),
            ("玩家施法后须间隔4秒才能再次施放。", "界面上显示间隔4秒。", "Cooldown Time"),
            ("Players must wait 3 seconds before using the spell again.",
             "Players wait 3 seconds for the menu.", "Cooldown Time"),
            ("Repairing the axe costs 8 coins.", "Repairing the axe grants 8 coins.", "Repair Cost"),
            ("疾跑每秒扣除5点体力。", "疾跑时恢复5点体力。", "Stamina Movement"),
            ("A guide records newly discovered creatures in the codex.",
             "The codex illustration shows creatures.", "Codex Journal"),
            ("农民种植小麦直到成熟后收获。", "农民收获金币。", "Farming Crop Cycle"),
            ("Three upgrades appear and the player chooses one.",
             "Three upgrades are automatically applied.", "Pick-One Upgrade Choice"),
            ("The boss enters a second form at half health.",
             "The boss portrait has a second form.", "Boss Phase Transition"),
            ("Rewind time by three seconds.", "Rewind the tutorial video.", "Time Rewind"),
            ("A new map is generated from the same seed.",
             "Seeds are planted on the map.", "Seeded Generation"),
            ("每次开局随机生成房间布局。", "每次开局显示房间布局。", "Procedural Level Rooms"),
            ("The shield absorbs 25 damage before breaking.",
             "The shield deals 25 damage.", "Shield"),
        ]
        self.check_pairs(pairs)

    def check_pairs(self, pairs):
        items = self.responses([text for yes, no, title in pairs for text in (yes, no)])
        for i, (yes, no, title) in enumerate(pairs):
            a, z = items[2 * i:2 * i + 2]
            with self.subTest(target=title, query=yes):
                good = [r["comparison"] for r in a["matches"] if r["node"]["title"] == title]
                self.assertTrue(good, [h["node"]["title"] for h in a["matches"]])
                detail = good[0]
                self.assertEqual(detail["relation"], "related")
                self.assertEqual(detail["strength"], "strong")
                self.assertGreaterEqual(len(set(detail["signals"])), 2)
                self.assertEqual(detail["lines"], [1])
                self.assertTrue(detail["signals"] and all(s in yes for s in detail["signals"]))
                self.assertNotIn(title, [h["node"]["title"] for h in z["matches"]
                                        if h["comparison"]["strength"] == "strong"])

    def test_effect_direction(self):
        pairs = [
            ("The cannon deals damage to nearby enemies.",
             "While a squadmate holds the flag, nearby allies take less damage from attacks.",
             "Area-of-Effect Attack"),
            ("迫击炮对附近敌人造成伤害。", "附近队友受到的攻击伤害降低。", "Area-of-Effect Attack"),
            ("An explosion damages nearby foes.", "| heal nearby allies | attack damage increased by 5 |",
             "Area-of-Effect Attack"),
        ]
        self.check_pairs(pairs)

    def test_event_boundaries_v212(self):
        cases = [
            "Repairing the sword never costs 3 coins.",
            "Repairing the sword. Potions cost 3 coins.",
            "Repairing the sword while trading items costs 3 coins.",
            "Repairing the sword\nCosts 3 coins.",
            "Repairing a helmet | food costs 3 coins",
            "Does repairing the helmet cost 3 coins?",
            "Repairing the helmet costs nothing and a sword costs 3 coins.",
            "The narrator says “Repairing the helmet costs 3 coins.”",
            "Repairing the helmet " + "x" * 98 + " costs 3 coins.",
        ]
        for reply in self.responses(cases):
            self.assertNotIn("Repair Cost", [h["node"]["title"] for h in reply["matches"]], reply["text"])

    def test_shared_scope_and_actors(self):
        probes = [
            ("You cannot rewind time or revive teammates.", "Revive Teammate"),
            ("The player cannot attack, sprint, or revive teammates.", "Revive Teammate"),
            ("The player cannot dodge or reflect incoming projectiles.", "Projectile Reflection"),
            ("队友复活了敌人。", "Revive Teammate"),
            ("The ally is reviving a fallen dragon.", "Revive Teammate"),
            ("附近友军受到的攻击伤害下降20%。", "Area-of-Effect Attack"),
            ("修理长剑｜食物消耗5金币", "Repair Cost"),
            ("修理长剑|食物消耗5金币", "Repair Cost"),
            ("The ally revives a hostile guard.", "Revive Teammate"),
            ("Players cannot move unless they rewind time.", "Time Rewind"),
            ("一个角色无法攻击，或者复活队友。", "Revive Teammate"),
        ]
        for reply, (_, title) in zip(self.responses([s for s, _ in probes]), probes, strict=True):
            with self.subTest(text=reply["text"]):
                self.assertNotIn(title, [h["node"]["title"] for h in reply["matches"]
                                         if h["comparison"]["strength"] == "strong"])

    def test_reselect_and_transition(self):
        area = "Area-of-Effect Attack"
        cases = [
            ("A blast triggers area damage on collision.", area, 1),
            ("附近敌人获得伤害减免。\n爆炸对半径内的敌人造成伤害。", area, 2),
            ("爆炸对附近敌人造成伤害并降低移速。", area, 1),
            ("I pay 10 coins to repair my sword.", "Repair Cost", 1),
            ("玩家指挥士兵攻击。", "Real-Time Unit Command", 1),
            ("The player cannot fly but can revive allies.", "Revive Teammate", 1),
            ("倒地的队友被扶起。", "Revive Teammate", 1),
        ]
        for reply, (text, title, line) in zip(self.responses([s for s, _, _ in cases]), cases, strict=True):
            with self.subTest(text=text):
                hits = [h["comparison"] for h in reply["matches"] if h["node"]["title"] == title]
                self.assertTrue(hits)
                self.assertEqual(hits[0]["strength"], "strong")
                self.assertEqual(hits[0]["lines"], [line])
                evidence = hits[0]["signals"]
                self.assertGreaterEqual(len(set(evidence)), 2)
                self.assertTrue(all(token in text.splitlines()[line - 1] for token in evidence))

    def test_graph_pages_and_scope(self):
        q = "Repairing a bow costs 9 gold. Rewind time by five seconds."
        for limit in (1, 10):
            a = self.responses([q], limit=limit)[0]
            self.assertGreaterEqual(a["total"], 2)
            if limit == 1:
                first = a
            else:
                self.assertEqual(first["matches"], a["matches"][:1])
                self.assertEqual(first["total"], a["total"])
        for restrictions in (dict(level="L1"), dict(source="gdi")):
            hits = self.query([q], **restrictions)[0]
            self.assertFalse({h["node"]["id"] for h in hits} &
                             {"definition.o:repair_cost", "definition.o:time_rewind"})


class ExcludedEvents(GraphEvents):
    release = "v2.12/evaluation"
