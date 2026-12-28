"""Evidence conjunction boundaries, ADR-0044/0053."""
from hashlib import sha256
import importlib.util
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[2] / "capabilities/v27/verified_choice.py"
spec = importlib.util.spec_from_file_location("verified_choice", SOURCE)
choice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(choice)


def fixture(**changes):
    words = ["累计能量达到五点", "冻结时间", "仅能选择一项", "选取强化后确认", "强化确认后立即生效"]
    kinds = ["trigger", "result", "constraint", "trigger", "result"]
    for pos, word in changes.items():
        words[int(pos)] = word
    text = "；".join(words)
    digest = sha256(text.encode("utf-8")).hexdigest()
    pin = ("project", "working", "receipt", "id", 2, digest)
    rows = []
    for i, word in enumerate(words):
        start = text.index(word)
        ref = dict(source_id="id", revision=2, sha256=digest, line=1, start=start, end=start+len(word),
                   excerpt=word, kind="design_file", name="gdd.md", offset_unit="unicode_code_point")
        fact = dict(id=str(i), kind=kinds[i], status="explicit", evidence_status="verified",
                    depends_on=[str(i-1)] if i else [], sources=[ref])
        rows.append((pin, "progress", fact))
    return rows, text, pin


class VerifiedChoiceTests(unittest.TestCase):
    def test_positive(self):
        for action in ("选取强化后确认", "确认选卡", "暂停、选牌、结束分别对应继续、确认和退出"):
            rows, text, pin = fixture(**{"3": action})
            joined, = choice.choices(reversed(rows), text, pin)
            self.assertEqual(joined["text"], text.replace("；", " "))
            self.assertEqual(joined["facts"], ["0", "1", "2", "3", "4"])

    def test_negatives(self):
        for i, phrase in [(0, "打开商店"), (1, "不停表"), (2, "任意选择一项或两项"),
                          (2, "设置菜单只选一项"), (3, "购买后确认"), (3, "技能升级设置"),
                          (3, "暂停、选牌、退出分别对应确认、浏览和结束"), (3, "选牌未确认"),
                          (4, "设置确认生效"), (4, "另一次升级确认立即生效"), (4, "永久升级确认生效"),
                          (4, "升级确认后不生效"), (4, "升级预览")]:
            with self.subTest(phrase=phrase):
                self.assertEqual([], choice.choices(*fixture(**{str(i): phrase})))

    def test_mixed_identities(self):
        for i in range(6):
            rows, text, pin = fixture()
            other = list(pin)
            other[i] = "another"
            rows[3] = (tuple(other), *rows[3][1:])
            self.assertEqual([], choice.choices(rows, text, pin))

    def test_neither_same_line_nor_same_group_is_proof(self):
        for index, deps in [(2, []), (3, []), (4, []), (4, ["1"]), (3, ["1", "2"]), (2, ["3"])]:
            rows, text, pin = fixture()
            rows[index][2]["depends_on"] = deps
            self.assertEqual([], choice.choices(rows, text, pin))
        rows, text, pin = fixture()
        rows[4] = (pin, "other", rows[4][2])
        self.assertEqual([], choice.choices(rows, text, pin))

    def test_provenance(self):
        for field, value in [("line", 2), ("revision", 3), ("source_id", "foreign"), ("start", 0),
                             ("sha256", "wrong"), ("excerpt", "升级确认后立即生效")]:
            rows, text, pin = fixture()
            rows[-1][2]["sources"][0][field] = value
            self.assertEqual([], choice.choices(rows, text, pin))
        for field, value in [("status", "inferred"), ("evidence_status", "open"), ("kind", "pillar")]:
            rows, text, pin = fixture()
            rows[3][2][field] = value
            self.assertEqual([], choice.choices(rows, text, pin))
        rows, text, pin = fixture()
        self.assertEqual([], choice.choices(rows + rows, text, pin))
        self.assertEqual([], choice.choices(rows, text + " ", pin))

    def test_disconnected_operation(self):
        for index in (2, 4):
            rows, text, pin = fixture()
            rows[index][2]["depends_on"] = ["external"]
            self.assertEqual([], choice.choices(rows, text, pin))


if __name__ == "__main__":
    unittest.main()
