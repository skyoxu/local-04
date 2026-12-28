"""Verified same-operation evidence for run.pick. ADR-0044 (producer), ADR-0053 (consumer).

This is an input projection, not a new reader or a project rule. Call once per
verified, current report. Never pool rows across projects, versions or reports.
"""
import hashlib
import re

TARGET = "definition.o:pick_one_upgrade_choice"
_SEPARATORS = re.compile(r"[;；。!?！？\n\r\u2028\u2029]")
_VETO = re.compile(
    r"另一次|另一个|另一项|下次|下轮|下局|局外|永久|商店|菜单|配置|设置|选项卡|画面|外观|"
    r"界面主题|语言|音量|键位|难度|皮肤|照片|预览|展示|无需|不是|并非|不可|不能|不再|"
    r"不|未|禁止|取消|可能|可选多|多选|待定|示例|假设|例如|仅显示|无效|演示|预设|装备栏|下局"
)
_ONE = re.compile(r"(?:只|仅|限)(?:能|可|允许)?选(?:择|取)?(?:其中)?[一1](?:张|项|个|种)(?:卡牌?|奖励|强化|升级)?$")
_CHOICE = re.compile(r"(?:选择|选取|挑选|选)(?:卡牌?|牌|升级|强化|奖励|增益)|(?:升级|奖励|强化|卡牌)(?:选取|选择)")
_CONFIRM = re.compile(r"确认|确定|提交|应用")
_RESULT = re.compile(r"(?:本次|所选|选中|当前)?(?:升级|强化|增益|奖励)(?:效果)?(?:在|经)?(?:确认|确定|提交|应用)(?:后)?(?:立即|马上|即时|即刻|直接)?(?:生效|应用|获得|加入本局|提升)$")
_PROGRESS = re.compile(r"(?:累计|累积|收集|获得|拾取|达到|达成|跨过|超过|升至|升到).{0,16}(?:[0-9一二三四五六七八九十百]|阈值|门槛)")
_PAUSE = re.compile(r"停表|暂停(?:计时|战斗|游戏|时间|场上)|冻结(?:时间|战斗|计时|场上)")
_ROLES = ("trigger", "result", "constraint", "trigger", "result")


def _confirms_choice(text):
    # A list of controls is not a bag of actions. Match positions in parallel lists.
    if "分别" in text:
        parts = re.split(r"分别(?:提供|对应|为|显示|映射到)", text)
        if len(parts) != 2:
            return False
        actions, commands = (re.split(r"[、,，]|以及|和|与", s) for s in parts)
        if len(actions) != len(commands) or any(not s for s in actions + commands):
            return False
        return sum(bool(_CHOICE.fullmatch(a) and _CONFIRM.fullmatch(c))
                   for a, c in zip(actions, commands)) == 1
    return bool(re.fullmatch(r"(?:点击|按下)?" + "(?:" + _CONFIRM.pattern + ")" +
                             r"(?:本次|当前)?(?:" + _CHOICE.pattern + ")", text) or
                re.fullmatch(r"(?:" + _CHOICE.pattern + r")(?:时|后|并|需要|点击|按下|并点击|后点击)?(?:"
                             + _CONFIRM.pattern + ")", text))


def _cite(fact, pin, text):
    if fact.get("status") != "explicit" or fact.get("evidence_status") != "verified":
        return None
    refs = fact.get("sources", ())
    if len(refs) != 1:
        return None
    ref = refs[0]
    if (ref.get("source_id"), ref.get("revision"), ref.get("sha256")) != pin[3:]:
        return None
    if ref.get("kind") != "design_file" or ref.get("name") != "gdd.md":
        return None
    start, end, line = (ref.get(k) for k in ("start", "end", "line"))
    if not all(type(n) is int for n in (start, end, line)) or not 0 <= start < end <= len(text):
        return None
    lines = re.split(r"\r\n?|\n", text[:start])
    if line != len(lines) or text[start:end] != ref.get("excerpt"):
        return None
    raw = ref["excerpt"].strip()
    clean = re.sub(r"[ \t]", "", raw.rstrip("。；"))
    if (not clean or len(clean) > 100 or _SEPARATORS.search(clean) or _VETO.search(clean)
            or ref.get("offset_unit") != "unicode_code_point"):
        return None
    return raw, clean, line


def _chain(index, leaf, pin, text):
    reverse = []
    for role in reversed(_ROLES):
        if not leaf or leaf.get("kind") != role or leaf["id"] in reverse:
            return
        reverse.append(leaf["id"])
        if len(reverse) == len(_ROLES):
            break
        deps = leaf.get("depends_on")
        if not isinstance(deps, list) or len(deps) != 1:
            return
        leaf = index.get(deps[0])
    keys = list(reversed(reverse))
    if any(key in keys for key in leaf.get("depends_on", ())):
        return
    quotes = [_cite(index[key], pin, text) for key in keys]
    if not all(quotes):
        return
    gate, pause, single, confirm, result = [q[1] for q in quotes]
    if (not _PROGRESS.search(gate) or not _PAUSE.search(pause)
            or not _ONE.fullmatch(single.removeprefix("每次").removeprefix("每轮").removeprefix("本次"))
            or not _confirms_choice(confirm) or not _RESULT.fullmatch(result)):
        return
    query = " ".join(q[0] for q in quotes)
    if len(query) <= 1024:
        return dict(text=query, facts=keys, lines=list(dict.fromkeys(q[2] for q in quotes)),
                    anchor=quotes[-1][0], anchor_line=quotes[-1][2])


def choices(bound_rows, text, pin):
    """Each (scope, group, fact) must be from the same verified result."""
    if (len(pin) != 6 or not all(pin) or type(pin[4]) is not int
            or pin[5] != hashlib.sha256(text.encode("utf-8")).hexdigest()):
        return []
    groups, known, output = {}, set(), []
    for identity, group, fact in bound_rows:
        if identity != pin or not group or not fact.get("id") or fact["id"] in known:
            return []
        known.add(fact["id"])
        groups.setdefault(group, {})[fact["id"]] = fact
    for group, index in groups.items():
        for fact in index.values():
            if fact.get("kind") != "result":
                continue
            match = _chain(index, fact, pin, text)
            if match:
                output.append(dict(match, group=group))
    # A single-choice constraint cannot authorize two competing confirmation chains.
    counts = {}
    for match in output:
        key = match["facts"][2]
        counts[key] = counts.get(key, 0) + 1
    return [m for m in output if counts[m["facts"][2]] == 1]
