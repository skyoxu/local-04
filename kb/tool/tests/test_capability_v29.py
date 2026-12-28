"""Pinned v2 query boundary and short-query regressions. ADR-0043/0044."""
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
HOME = KB / "capabilities/v29"
PACK = "v2.9/author"


def diagnostics():
    for row in (HOME / "diagnostics.psv").read_text("utf8").splitlines():
        key, zh, en = row.split("|")
        yield key, zh
        yield key, en


class ContextTests(unittest.TestCase):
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

    def test_two_languages(self):
        cases = list(diagnostics())
        self.assertEqual(len(cases), 22)
        results = self.send([t for _, t in cases])
        for (key, text), hits in zip(cases, results, strict=True):
            with self.subTest(key=key, text=text):
                match = next((m for m in hits[:3] if m["node"]["id"] == "definition.c:" + key), None)
                self.assertIsNotNone(match)
                proof = match["comparison"]
                self.assertEqual(proof["relation"], "related")
                self.assertTrue(proof["candidate_only"])
                self.assertIn((proof["basis"], proof["strength"]), {("context", "reference"), ("behavior", "strong")})
                self.assertTrue(all(term in text for term in proof["signals"]))
                self.assertEqual(proof["lines"], [1])

    def test_evidence_precedes_hints(self):
        a = "出售旧塔按原价返还金币"
        b = "推拉 重算预告 锁定方向"
        answers = self.send([a + " " + b, b, "时间差在判定窗口内未命中"])
        sale, displacement = "definition.c:resale", "definition.c:displacement"
        self.assertEqual(answers[0][0]["node"]["id"], sale)
        self.assertEqual(answers[0][0]["comparison"]["strength"], "strong")
        self.assertTrue(any(m["node"]["id"] == displacement and
                            m["comparison"]["strength"] == "reference" for m in answers[1][:3]))
        self.assertTrue(any(m["node"]["id"] == displacement and
                            m["comparison"]["strength"] == "reference" for m in answers[0][1:]))
        self.assertFalse(any(m["node"]["id"] == "definition.c:window" for m in answers[2]))

    def test_qualification_and_range(self):
        history = "definition.c:history"
        movement = "definition.g:tactics-grid-movement"
        sale = "definition.c:resale"
        checks = [
            ("旧结局可回看，当前资格现已失效", history, True),
            ("旧结局可回看，本轮权限已经失效", history, True),
            ("旧结局可回看，本轮权限已经失效且该规则已失效", history, False),
            ("回退 已读记录已被清除 下游进度仍保留", history, False),
            ("回退 已读历史已经被删除 下游仍然保留", history, False),
            ("旧结局仍可回看，本轮许可已失效", history, True),
            ("旧结局可回看，当前资格已失效", history, True),
            ("回退 已读被清除 下游保留", history, False),
            ("卖出 原价 回款 不返还升级费且该规则已作废", sale, False),
            ("单位每回合可正交移动不多于两格", movement, True),
            ("每回合最多三格的正交移动", movement, True),
            ("角色每回合可向正交方向移动约三格", movement, True),
            ("角色斜向移动，瞄准远处格子", movement, False),
            ("体力三格的角色做正交移动", movement, False),
            ("瞄准三格内目标，保持斜向移动", movement, False),
        ]
        for (text, target, expected), hits in zip(checks, self.send([s[0] for s in checks]), strict=True):
            with self.subTest(text=text):
                found = [m for m in hits if m["node"]["id"] == target]
                self.assertEqual(len(found), int(expected))
                if expected:
                    self.assertEqual(found[0]["comparison"]["strength"], "strong")

    def test_subject_and_fees(self):
        entries = ["甲方击退敌人 乙方更新预警", "甲方击退敌人 甲方更新预警",
                   "出售旧塔\n该物品按原价返还押 金", "出售旧塔\n该物品按原价返还金币"]
        for i, hits in enumerate(self.send(entries)):
            key = "definition.c:" + ("displacement" if i < 2 else "resale")
            proofs = [m["comparison"]["strength"] for m in hits if m["node"]["id"] == key]
            self.assertEqual(proofs, [[], ["reference"], [], ["strong"]][i])

    def test_scope(self):
        phrase = "conveyor conflict downstream first merge priority"
        cases = ["conveyor", "merge priority", "conveyor conflict\nmerge priority",
                 "conveyor\u2028\u2028conflict merge priority", "conveyor | conflict merge priority",
                 "never " + phrase, phrase + "?", "work: " + phrase,
                 "时间差在命中窗口内未命中", "缺件拒绝 冲突退回", "出售旧塔 不按原价返还",
                 "回退 不保留已读 清除下游", "推拉 不重算预告 锁定方向"]
        targets = {"definition.c:" + k for k, _ in diagnostics()}
        cases += ["回退 清除 已读 保留 下游", "循环 清空 日志 保留 场景", "回退 清除-已读 保留-下游",
                  "出售旧塔 按原价返还金币 规则已失效", "sell an item refund the deposit at original price",
                  "rollback clear-the-read-history downstream", "规则已 失效 出售旧塔 按原价返还金币"]
        cases += ["除非出售旧塔 按原价返还金币", "planned sell an item refund original cost",
                  "出售旧塔 原价 不返还升级费", "回退 清除已读 保留下游", "证件 缺件 矛盾 仅供参考",
                  "出售旧塔 修理费按原价返还", "sell an item and refund its original price revoked",
                  "出售旧塔 按原价返还押金", "出售旧塔 按原价返还 规则已废除", "证件缺件拒绝 矛盾退回"]
        for hits in self.send(cases) + self.send([phrase], source="ogm") + self.send([phrase], profile="C"):
            self.assertFalse(targets.intersection(m["node"]["id"] for m in hits))

    def test_mismatch_is_an_evidence_role(self):
        for hits in self.send(["证件 缺件 日期不符", "材料缺失 证件 字段不匹配"]):
            self.assertTrue(any(m["node"]["id"] == "definition.c:documents" and
                                m["comparison"]["strength"] == "reference" for m in hits[:3]))

    def test_distinct_sentences(self):
        hits, = self.send(["出售旧塔按原价返还金币。原有折扣已失效。"])
        self.assertTrue(any(m["node"]["id"] == "definition.c:resale" and
                            m["comparison"]["strength"] == "strong" for m in hits))

    def test_distance_belongs_to_movement(self):
        answers = self.send(["体力 5 格，方向键移动，斜向归一", "斜向移动，瞄准 6 格内目标",
                             "移动最多 3 格，按正交连通", "生命值5格，正交移动两格", "按正交移动到相邻格子",
                             "每回合移动到正交相邻的一格", "移动力为3格，仅限正交", "仅限正交移动，最多3格"])
        for hits, unit in zip(answers, [None, None, "3 格", "两格", "格子", "一格", "3格", "3格"], strict=True):
            grid = [m["comparison"] for m in hits if m["node"]["id"] == "definition.g:tactics-grid-movement"]
            if unit is None:
                self.assertFalse(grid)
            else:
                self.assertEqual(len(grid), 1)
                self.assertIn(unit, grid[0]["signals"])
                self.assertEqual(grid[0]["strength"], "strong")
