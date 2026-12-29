"""Event roles and evidence scope. ADR-0043/0044/0045."""
from hashlib import sha256
import json
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

KB = Path(__file__).resolve().parents[2]
HOME = KB / "capabilities/v210"
PACK = "v2.10/author"


class RepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name)
        package = KB / "releases" / PACK
        anchor = json.loads((KB / "releases/manifest.json").read_bytes())[PACK]
        receipt = (package / "receipt.json").read_bytes()
        if sha256(receipt).hexdigest() != anchor["receipt_sha256"]:
            raise ValueError("wrong receipt")
        cls.pin = json.loads(receipt)
        archive = (package / "bundle.zip").read_bytes()
        if not (sha256(archive).hexdigest() == cls.pin["zip_sha256"] == anchor["zip_sha256"]):
            raise ValueError("wrong bundle")
        if cls.pin["snapshot_id"] != anchor["snapshot_id"]:
            raise ValueError("wrong snapshot")
        with ZipFile(BytesIO(archive)) as z:
            for file in (*cls.pin["retrieval"], "view.json"):
                (cls.folder / file).write_bytes(z.read(file))

    def send(self, texts, **options):
        items = [dict(dict(command="query", id=str(i), text=t, profile="D", limit=10, level="L2"), **options)
                 for i, t in enumerate(texts)]
        req = dict(schema="local-capability.request.v2", items=items, mode="author",
                   filter_sha256=self.pin["filter_sha256"], snapshot_id=self.pin["snapshot_id"])
        raw = subprocess.check_output([sys.executable, "-I", "-B", "reader25.py", "--mode", "author",
                                       "--view-sha256", self.pin["view_sha256"]], cwd=self.folder,
                                      input=json.dumps(req).encode(), timeout=140)
        answer = json.loads(raw)
        self.assertEqual(answer["snapshot_id"], req["snapshot_id"])
        self.assertEqual(answer["status"], "batch")
        self.assertEqual(len(answer["items"]), len(items))
        return [item["matches"] for item in answer["items"]]

    def test_event_boundaries(self):
        samples = [
            ("Poison saps 2 HP from the target every 4 seconds.", "damage_over_time", "strong"),
            ("The curse saps health every turn.", "damage_over_time", "strong"),
            ("灼烧每过三秒就少两点生命。", "damage_over_time", "strong"),
            ("只要诅咒还没解除，勇士每过两秒便少一格血。", "damage_over_time", "strong"),
            ("Venom never saps four hit points every turn.", "damage_over_time", None),
            ("每过两秒少一格体力。", "damage_over_time", None),
            ("爆炸范围内的友军也可能被炸伤。", "friendly_fire", "strong"),
            ("敌方爆炸范围内的同伴也可能被炸伤。", "friendly_fire", None),
            ("爆炸范围内的队友不可能被炸伤。", "friendly_fire", None),
            ("爆炸范围内的同伴也可能被炸伤？", "friendly_fire", None),
            ("An invisible attraction pulls loose objects toward the core.", "gravity", "reference"),
            ("A gravity well bends the trajectory of falling debris toward its core.", "gravity", "strong"),
            ("炮塔12发射火箭。\n炮塔12等待五秒才能再次发射。", "cooldown_time", "joined"),
            ("炮塔1发射火箭。\n炮塔11等待五秒才能再次发射。", "cooldown_time", "separate"),
            ("炮塔2发射导弹。\n\n炮塔2等待三秒才能再次发射。", "cooldown_time", "separate"),
            ("炮塔2发射导弹。\n炮塔2等待三秒才能再次装填。", "cooldown_time", "separate"),
            ("奔跑消耗角色体力。\n另一名角色休息后恢复体力。", "stamina", None),
            ("冲刺消耗角色体力。\n另一位角色恢复体力。", "stamina", None),
            ("角色翻滚消耗体力，停止动作后体力逐渐恢复。", "stamina", "strong"),
            ("取消在建订单全额返款", "c:queue_refund", "strong"),
            ("撤销生产中的订单会全额退款。", "c:queue_refund", "strong"),
            ("取消在建订单并不全额返款", "c:queue_refund", None),
            ("取消在建订单只退一半", "c:queue_refund", None),
            ("取消在建订单全额返款已作废", "c:queue_refund", None),
        ]
        items = self.send([s[0] for s in samples])
        for (text, key, expected), hits in zip(samples, items, strict=True):
            with self.subTest(text=text):
                self.check_case(text, key, expected, hits)

    def check_case(self, text, key, expected, hits):
        name = "definition." + (key if ":" in key else "o:" + key)
        found = [m["comparison"] for m in hits if m["node"]["id"] == name]
        if expected is None:
            self.assertFalse(found)
        elif expected == "separate":
            self.assertFalse(any(len(m.get("lines", [])) > 1 for m in found))
        else:
            self.assertTrue(found)
            proof = found[0]
            self.assertTrue(proof["candidate_only"])
            self.assertEqual(proof["strength"], "strong" if expected == "joined" else expected)
            if expected == "joined":
                self.assertEqual(proof["lines"], [1, 2])
                self.assertIn("等待", proof["signals"])
                self.assertIn("开火" if "开火" in text else "发射", proof["signals"])
                if "3 秒" in text:
                    self.assertIn("3 秒", proof["signals"])
            if "lines" in proof:
                self.assertTrue(all(w in text for w in proof["signals"]))

    def test_single_reserve(self):
        single, = self.send(["奔跑消耗角色体力。"])
        self.check_case("奔跑消耗角色体力。", "stamina", "reference", single)

    def test_review_paths(self):
        cases = [
            ("爆炸范围内的队友未受到伤害。", "friendly_fire", None),
            ("An invisible attraction pulls loose objects toward the core of the room.", "gravity", "reference"),
            ("奔跑消耗角色体力。\n另一名角色休息后体力逐渐恢复。", "stamina", None),
            ("炮塔2发射导弹。\n炮塔2等待 3 秒才能再次发射。", "cooldown_time", "joined"),
            ("角色1奔跑消耗体力。\n角色2休息后恢复体力。", "stamina", None),
            ("奔跑消耗角色体力。\n另一名角色的体力在休息时恢复。", "stamina", None),
            ("炮塔2发射导弹。\n炮塔2等待三秒才能再次发射导弹。", "cooldown_time", "joined"),
            ("炮塔2发射导弹。\n炮塔2等待三秒才能再次发射子弹。", "cooldown_time", "separate"),
            ("爆炸范围内的队友均未受伤。", "friendly_fire", None),
            ("说明\n爆炸范围内的队友均未受伤。", "friendly_fire", None),
            ("说明\n炮塔2发射导弹。\n炮塔2等待三秒才能再次发射子弹。", "cooldown_time", "separate"),
            ("角色1奔跑消耗体力，角色2休息后恢复体力。", "stamina", None),
            ("炮塔2发射导弹。\n炮塔2等待三秒才能再次维修。", "cooldown_time", "separate"),
            ("爆炸范围内的队友未受到任何伤害。", "friendly_fire", None),
            ("炮塔2发射了导弹。\n炮塔2等待三秒才能再次装填。", "cooldown_time", "separate"),
            ("我方炮弹使队友受伤，但是敌人未受伤。", "friendly_fire", "strong"),
            ("说明\n奔跑消耗角色体力。\n另一名角色休息后恢复体力。", "stamina", None),
            ("Attraction from gravity pulls objects together.", "gravity", "strong"),
            ("炮塔2发射导弹。\n炮塔#2等待三秒才能再次发射。", "cooldown_time", "joined"),
            ("炮塔2发射导弹。\n炮塔2等待三秒才能再次转向。", "cooldown_time", "separate"),
            ("爆炸范围内的队友受伤，敌人未受伤。", "friendly_fire", "strong"),
            ("The attraction of gravity pulls debris into orbit.", "gravity", "strong"),
            ("奔跑消耗角色体力。\n休息后，另一名角色恢复体力。", "stamina", None),
            ("角色甲奔跑消耗体力。\n角色乙休息后恢复体力。", "stamina", None),
            ("玩家中毒，敌人每过2秒少1点血", "damage_over_time", None),
            ("勇士中毒，勇士每过2秒少1点血", "damage_over_time", "strong"),
            ("炮塔1开火\n该炮塔等待3秒才能再次开火", "cooldown_time", "joined"),
            ("说明\n炮塔2发射导弹。\n炮塔2等待三秒才能再次装填。", "cooldown_time", "separate"),
            ("炮塔1发射导弹。\n该炮塔等待三秒才能再次装填。", "cooldown_time", "separate"),
            ("炮塔2发射导弹。\n炮塔2等待三秒才能再次发射。", "cooldown_time", "joined"),
            ("An invisible attraction  pulls loose objects toward the core.", "gravity", "reference"),
            ("A radial attraction pulls debris toward the centre.", "gravity", "reference"),
        ]
        for (text, name, expected), hits in zip(cases, self.send([r[0] for r in cases]), strict=True):
            with self.subTest(text=text):
                self.check_case(text, name, expected, hits)
        text = "冷却说明\n炮塔2发射导弹。\n炮塔2等待三秒才能再次发射。"
        matches, = self.send([text])
        self.assertEqual(matches[0]["comparison"]["lines"], [2, 3])
        self.assertEqual(matches[0]["node"]["id"], "definition.o:cooldown_time")

    def test_limits(self):
        text = "撤销生产中的订单会全额退款。"
        inputs = ["作品：" + text, "work:" + text, "《Heavy Rain》" + text]
        for matches in self.send(inputs):
            self.assertFalse(any(m["node"]["id"] == "definition.c:queue_refund" for m in matches))
        for opts in [dict(profile="C"), dict(level="L1"), dict(source="gdi")]:
            matches, = self.send([text], **opts)
            self.assertFalse(any(m["node"]["id"] == "definition.c:queue_refund" for m in matches))

    def test_work_prefix(self):
        inputs = ["《DOOM》爆炸范围内的队友均未受伤。",
                  "《DOOM》An invisible attraction pulls loose objects toward the core."]
        fire, field = self.send(inputs, source="ogm")
        self.check_case(inputs[0], "friendly_fire", None, fire)
        self.check_case(inputs[1], "gravity", "reference", field)
