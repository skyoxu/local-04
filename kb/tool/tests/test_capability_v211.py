"""Black-box event retrieval across the shipped D-profile reader. ADR-0043/0044."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

KB = Path(__file__).resolve().parents[2]
AUTHOR = "v2.11/author"


class NaturalTests(unittest.TestCase):
    release = AUTHOR

    @classmethod
    def setUpClass(cls):
        folder = KB / "releases" / cls.release
        manifest = json.loads((KB / "releases/manifest.json").read_bytes())[cls.release]
        raw = (folder / "receipt.json").read_bytes()
        if sha256(raw).hexdigest() != manifest["receipt_sha256"]:
            raise ValueError("receipt mismatch")
        cls.pin = json.loads(raw)
        archive = (folder / "bundle.zip").read_bytes()
        if sha256(archive).hexdigest() != manifest["zip_sha256"]:
            raise ValueError("archive mismatch")
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.location = Path(temp.name)
        with ZipFile(BytesIO(archive)) as package:
            for f in (*cls.pin["retrieval"], "view.json"):
                (cls.location / f).write_bytes(package.read(f))

    def responses(self, texts, **options):
        req = dict(schema="local-capability.request.v2", mode=self.pin["mode"],
                   snapshot_id=self.pin["snapshot_id"], filter_sha256=self.pin["filter_sha256"],
                   items=[dict(dict(command="query", id=str(i), text=t, profile="D", limit=10, level="L2"),
                               **options) for i, t in enumerate(texts)])
        command = [sys.executable, "-I", "-B", "reader25.py", "--mode", self.pin["mode"],
                   "--view-sha256", self.pin["view_sha256"]]
        data = json.loads(subprocess.check_output(command, input=json.dumps(req).encode(),
                                                  cwd=self.location, timeout=120))
        self.assertEqual((data["status"], data["snapshot_id"]), ("batch", self.pin["snapshot_id"]))
        self.assertEqual(len(data["items"]), len(texts))
        for request, actual in zip(req["items"], data["items"], strict=True):
            self.assertIn(actual["status"], ("hit", "multiple", "zero_hit"), request)
            self.assertEqual(actual["text"], request["text"])
        return data["items"]

    def query(self, texts, **options):
        return [r["matches"] for r in self.responses(texts, **options)]

    def test_roles(self):
        cases = [
            ("答对后解锁新的跳跃技能。", "unlockable_abilities"),
            ("| 法术 | 消耗两点法力 |", "g:spell-resource-meter"),
            ("施法会消耗20魔力。", "g:spell-resource-meter"),
            ("Hero gains 1.5 seconds of invulnerability.", "invincibility_frames"),
            ("英雄获得 2 秒无敌。", "invincibility_frames"),
            ("You can combine three ingredients to make a tonic.", "recipe_crafting"),
            ("每消除20行升一级。", "level_up"),
            ("A round shield blocks arrows.", "block"),
            ("Jump off a wall.", "wall_jump"),
            ("A critical strike doubles damage.", "critical_hit"),
            ("| 手牌 | 每回合摸牌两张 |", "g:card-draw-hand-management"),
            ("Claim control of three territories.", "territory_control"),
            ("剧情走向会随选择改变。", "branching_dialogue"),
            ("Unlock a new skill after reaching a threshold.", "unlockable_abilities"),
            ("The blast deals area damage.", "area_of_effect_attack"),
            ("The trader sells items for gold.", "trading"),
            ("角色击败目标后获得经验值。", "experience_points"),
        ]
        responses = self.query([t for t, _ in cases])
        for (text, name), hits in zip(cases, responses, strict=True):
            key = "definition." + (name if ":" in name else "o:" + name)
            with self.subTest(text=text):
                self.assertIn(key, [h["node"]["id"] for h in hits[:3]])
                proof = next(h["comparison"] for h in hits if h["node"]["id"] == key)
                self.assertEqual((proof["relation"], proof["strength"]), ("related", "strong"))
                self.assertTrue(proof["candidate_only"])
                if proof["basis"] == "behavior":
                    self.assertEqual(proof["lines"], [1])
                    self.assertTrue(proof["signals"] and all(s in text for s in proof["signals"]))

    def test_false_friends(self):
        cases = [
            ("受到的伤害会持续保留到下回合。", "damage_over_time"),
            ("他说。“你们先冲刺，我留下。”", "dash"),
            ("“最后一周，大家冲刺一下业绩！”", "dash"),
            ("Sift gravel by shaking the screen over a bucket.", "screen_shake"),
            ("The miner shakes the screen to separate sand from ore.", "screen_shake"),
            ("A shield reduces ally damage from attacks.", "block"),
            ("玩家翻滚躲开子弹。", "hiding"),
            ("解锁功能在下个版本再考虑。", "unlockable_abilities"),
            ("The blast deals no area damage.", "area_of_effect_attack"),
            ("A shield icon is displayed beside an attack button.", "block"),
            ("技能不会消耗法力。", "g:spell-resource-meter"),
            ("The spell costs no mana.", "g:spell-resource-meter"),
            ("The player cannot buy items with gold.", "shop"),
            ("The merchant sells bows. Gold is the title color.", "trading"),
            ("The merchant sells bows, another player hoards gold.", "trading"),
            ("Player A sells wood\nPlayer B earns gold.", "trading"),
            ("Is the skill on cooldown?", "cooldown_time"),
            ("技能消耗在设计中尚未确定，法力仅用于展示。", "g:spell-resource-meter"),
        ]
        replies = self.query([s for s, _ in cases])
        for (text, name), hits in zip(cases, replies, strict=True):
            with self.subTest(text=text):
                self.assertNotIn("definition." + (name if ":" in name else "o:" + name),
                                 [h["node"]["id"] for h in hits if h["comparison"]["strength"] == "strong"])

    def test_context(self):
        texts = ["角色躲进箱子里避开敌人。", "击中敌人时屏幕震动。", "玩家按键冲刺。", "毒素让目标每秒受到2点伤害。",
                 "No damage.\nThe blast deals area damage.", "无人关注。\n\n技能消耗3点法力。"]
        names = ["hiding", "screen_shake", "dash", "damage_over_time", "area_of_effect_attack", "g:spell-resource-meter"]
        for text, hits, name in zip(texts, self.query(texts), names, strict=True):
            key = "definition." + (name if ":" in name else "o:" + name)
            with self.subTest(text=text):
                self.assertIn(key, [h["node"]["id"] for h in hits if h["comparison"]["strength"] == "strong"])
                if "\n" in text:
                    proof = next(h["comparison"] for h in hits if h["node"]["id"] == key)
                    self.assertEqual(proof.get("lines"), [1 + text.count("\n")])

    def test_event_boundaries(self):
        cases = [
            ("演员排练台词：“施法会消耗20魔力。”", "g:spell-resource-meter"),
            ("完成任务后仍未解锁技能。", "unlockable_abilities"),
            ("Jump over a wall.", "wall_jump"),
            ("选项改变结局画面字体。", "branching_dialogue"),
            ("是否允许选项改变结局", "branching_dialogue"),
            ("Do spells cost mana while moving?", "g:spell-resource-meter"),
            ("法术用于侦察，坐骑移动消耗能量。", "g:spell-resource-meter"),
            ("法术用于侦察，敌方移动消耗能量。", "g:spell-resource-meter"),
            ("The weapon cooldown is disabled.", "cooldown_time"),
            ("失败后由辅助职业治疗队友", "assist_mode"),
            ("伤害持续保留。伤害数值可查。", "damage_over_time"),
            ("玩家完成任务后解锁一张壁纸。", "unlockable_abilities"),
            ("A spell is active while another player consumes energy.", "g:spell-resource-meter"),
            ("The trader sells items for gold in a mockup.", "trading"),
            ("Control all input from the active zone.", "territory_control"),
            ("选择菜单就能改变剧情字幕。", "branching_dialogue"),
        ]
        for (text, name), hits in zip(cases, self.query([s for s, _ in cases]), strict=True):
            with self.subTest(text=text):
                key = "definition." + (name if ":" in name else "o:" + name)
                self.assertFalse(any(h["node"]["id"] == key and h["comparison"]["strength"] == "strong"
                                     for h in hits))

    def test_independent_evidence(self):
        cases = [
            ("炮塔可以旋转。法术冷却3秒。", "cooldown_time"),
            ("占领据点。", "territory_control"),
            ("据点被占领。", "territory_control"),
            ("中毒后每秒扣血，伤害记录会保留。", "damage_over_time"),
            ("炮塔射击后进入冷却。击败首领后解锁新技能。", "unlockable_abilities"),
            ("伤害持续保留。流血造成持续伤害。", "damage_over_time"),
            ("A hero carries a shield. Does the shield block damage? A shield blocks arrows.", "block"),
        ]
        for (text, name), hits in zip(cases, self.query([s for s, _ in cases]), strict=True):
            with self.subTest(text=text):
                self.assertIn("definition.o:" + name, [h["node"]["id"] for h in hits])

    def test_utterances(self):
        speech = "“最后一周，大家冲刺一下业绩！”"
        for row in self.query([speech, "《Heavy Rain》" + speech]):
            self.assertFalse([h for h in row if h["comparison"]["strength"] == "strong"])

    def test_uncertain_scope(self):
        text = "炮塔攻击后进入冷却。击败首领后解锁新技能。"
        for limit in (1, 10):
            hits = self.query([text], limit=limit)[0]
            self.assertEqual(hits[0]["node"]["id"], "definition.o:unlockable_abilities")
            self.assertNotIn("definition.o:cooldown_time", [h["node"]["id"] for h in hits])

    def test_action_binding(self):
        cases = [
            ("The actor says “The screen shakes.”", "screen_shake"),
            ("台词：“快冲刺。”玩家不会冲刺。", "dash"),
            ("伤害持续保留，倒计时每秒跳动一次。", "damage_over_time"),
            ("The spell ends when the mount consumes energy.", "g:spell-resource-meter"),
            ("技能结束时坐骑移动消耗能量。", "g:spell-resource-meter"),
            ("点击节拍器调整音频采样率。", "rhythm_timing"),
            ("盾牌不抵挡攻击。", "block"),
            ("玩家施法期间坐骑移动消耗能量。", "g:spell-resource-meter"),
            ("玩家在敌人附近不会受到伤害。", "area_of_effect_attack"),
            ("每一波敌人离场。", "wave_generation"),
            ("| 伤害 | 射程 | 攻击范围 |", "area_of_effect_attack"),
            ("Two ingredients are shown on a combinatorial chart.", "recipe_crafting"),
            ("Trading goods and funds was revoked.", "trading"),
            ("A traveler occupies a region.", "territory_control"),
            ("测试目标是五分钟内完成新手关。", "timed_challenge"),
        ]
        for (text, name), hits in zip(cases, self.query([s for s, _ in cases]), strict=True):
            with self.subTest(text=text):
                key = "definition." + (name if ":" in name else "o:" + name)
                self.assertNotIn(key, [h["node"]["id"] for h in hits if h["comparison"]["strength"] == "strong"])

    def test_polarity(self):
        negative = ["Do spells consume mana in “night battles”?", "法术不耗费魔力。", "法术消耗魔力，规则已废除。",
                    "The mage prepares a spell as the mount consumes energy.", "A permanently invincible hero carries 3 swords.",
                    "The hero is not immune to damage for 2 seconds.", "The underwater oxygen display drains the battery.",
                    "台词：“注意，\n施法消耗3点魔力。\n后退！”"]
        for s, hits in zip(negative, self.query(negative), strict=True):
            with self.subTest(text=s):
                self.assertFalse([h["node"]["id"] for h in hits if h["comparison"]["strength"] == "strong"])
        positive = [("The hero is immune to damage for 2 seconds.", "invincibility_frames"),
                    ("玩家钻入草丛躲避敌人。", "hiding"), ("Air Dash.\n“冲刺！”", "air_dash"),
                    ("冷却说明\n炮塔2发射导弹。\n炮塔2等待三秒才能再次发射。\n角色躲进箱子里避开敌人。", "hiding")]
        for (s, name), hits in zip(positive, self.query([s for s, _ in positive]), strict=True):
            with self.subTest(text=s):
                self.assertIn("definition.o:" + name, [h["node"]["id"] for h in hits
                                                       if h["comparison"]["strength"] == "strong"])

    def test_quote_line_numbers(self):
        separators = ["\n", "\r\n", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"]
        texts = ["“The actor" + br + "speaks.”\n施法消耗3点魔力。" for br in separators]
        for row in self.query(texts):
            hit = next(m for m in row if m["node"]["id"] == "definition.g:spell-resource-meter")
            self.assertEqual(hit["comparison"]["lines"], [3])

    def test_signal_bounds(self):
        texts = ["施法" + (" " * n) + "消耗魔力" for n in (90, 91)]
        a, z = self.query(texts)
        key = "definition.g:spell-resource-meter"
        match = next(h["comparison"] for h in a if h["node"]["id"] == key)
        self.assertEqual((match["basis"], match["lines"], match["signals"]),
                         ("behavior", [1], ["施法", "消耗", "魔力"]))
        self.assertNotIn(key, [h["node"]["id"] for h in z])

    def test_page(self):
        text = "炮塔攻击后进入冷却。击败首领后解锁新技能。施法消耗3点魔力。"
        small, whole = [self.responses([text], limit=size)[0] for size in (1, 10)]
        self.assertEqual(small["status"], "multiple")
        self.assertEqual(whole["status"], "multiple")
        self.assertGreaterEqual(small["total"], 2)
        self.assertEqual(small["total"], whole["total"])
        self.assertEqual(small["matches"], whole["matches"][:1])
        self.assertNotIn("definition.o:cooldown_time", [h["node"]["id"] for h in whole["matches"]])

    def test_event_ownership(self):
        head = "炮塔攻击后进入冷却。\n"
        cases = [head + "法术冷却3秒。", head + "攻击不会进入冷却。", "台词：“技能冷却三秒。”"]
        key = "definition.o:cooldown_time"
        for size in (1, 10):
            active, negated, quoted = self.query(cases, limit=size)
            proof = next(h["comparison"] for h in active if h["node"]["id"] == key)
            self.assertEqual(proof["lines"], [2])
            self.assertIn("法术", proof["signals"])
            self.assertNotIn(key, [h["node"]["id"] for h in negated + quoted
                                   if h["comparison"]["strength"] == "strong"])

    def test_shared_denial(self):
        texts = ["The actor says “The screen shakes.” The screen never shakes.",
                 "Players cannot buy and sell items for gold.",
                 "炮塔进入冷却，玩家的法术冷却3秒。",
                 "The actor says “The screen shakes.” Then the screen shakes.",
                 "Players cannot buy. Merchants sell items for gold."]
        for size in (1, 10):
            hits = [{m["node"]["id"] for m in row if m["comparison"]["strength"] == "strong"}
                    for row in self.query(texts, limit=size)]
            self.assertNotIn("definition.o:screen_shake", hits[0])
            self.assertNotIn("definition.o:trading", hits[1])
            self.assertIn("definition.o:cooldown_time", hits[2])
            self.assertIn("definition.o:screen_shake", hits[3])
            self.assertIn("definition.o:trading", hits[4])

    def test_scopes(self):
        text = "英雄技能消耗四点法力。"
        key = "definition.g:spell-resource-meter"
        options = [dict(profile="C"), dict(source="ogm"), dict(level="L1")]
        for option in options:
            with self.subTest(option=option):
                self.assertNotIn(key, [h["node"]["id"] for h in self.query([text], **option)[0]])
        replies = self.query(["work:" + text, "《Heavy Rain》" + text])
        self.assertFalse(any(h["node"]["id"] == key for row in replies for h in row))


class EvaluationNaturalTests(NaturalTests):
    release = "v2.11/evaluation"
