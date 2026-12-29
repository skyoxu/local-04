"""Statement-local event admission for D/L2. ADR-0043 and ADR-0044."""
import heapq
from senses import NEGATIVE as _NEGATIVE211

_SENTENCE211 = re.compile(r"(?<=[。！？!?;；])|(?<!\d)\.|\.(?!\d)")
# Unmarked clause joins are ambiguous. Without a shared predicate we abstain,
# including when the second actor isn't present in a controlled vocabulary.
_BREAK211 = re.compile(
    r"[,，│]|\b(?:but|however|instead|whereas|while|and|yet|when|whenever|although|before|after(?!\s+\w+ing\b)|because|as)\b|(?:结束|失效|中止|终止|停止|完毕|关闭)[后时]|(?<![小时倒暂])时(?!间|限)(?=[\u3400-\u9fff])|但是|然而|而是|同时|期间|并且|以及", re.I)
_METADATA211 = re.compile(
    r"\b(?:placeholder|roadmap|mockup|button label|tool ?tip|pseudo-?code|unit test|flavou?r text|display|mock-up|icons?|"
    r"planned|example|deprecated|todo|interface|typography|subtitles?)\b|"
    r"试玩|观察目标|测试目标|界面|菜单|待实现|文案|占位|图标|示意图|未定|非玩法|仅展示|仅显示|仅用于展示|仅供参考|"
    r"未(?!来|知)|不(?!同|断|在线)|暂缓|待开发|已移除|未开放|不(?:耗费|耗|减少|解锁|增加|共享|花费|获得)|^\s*(?:>|//|#include|~~~|\x60)", re.I)
_QUOTES211 = re.compile(r'‘[^’]*(?:’|$)|“[^”]*(?:”|$)|「[^」]*(?:」|$)|"[^"]*(?:"|$)')
_EFFECT211 = {
    "definition.o:invincibility_frames": re.compile(r"\bimmune to damage\b|免疫伤害|不会受到伤害", re.I),
    "definition.o:permadeath": re.compile(r"无法复活"),
    "definition.o:idle_income": re.compile(r"不在线"),
    "definition.o:assist_mode": re.compile(r"未通过"),
}
_REVOKED211 = re.compile(r"\b(?:revoked|disabled|deprecated)\b|废止|废除|不再生效|已失效|作废|已移除", re.I)
# Use the existing polarity and domain constraints before proposing any new route.
_EXCLUSIONS211 = (_DENY, _NEGATIVE211, _METADATA211, _FRAME_VETO, *Index.phrase_exclusions)


def _witness211(text, slots):
    """Smallest non-overlapping assignment. At most three roles, eight masks."""
    matches = sorted((m.start(), m.end(), 1 << i) for i, slot in enumerate(slots)
                     for m in slot.finditer(text))
    best, states = None, {0: ()}
    # At each start, retain the latest possible first witness for each partial mask.
    ready = []
    for start, end, bit in matches:
        while ready and ready[0][0] <= start:
            _, mask, spans = heapq.heappop(ready)
            if mask not in states or states[mask][0] < spans[0]:
                states[mask] = spans
        for mask, spans in states.items():
            if mask & bit:
                continue
            used = spans + ((start, end),)
            width = end - used[0][0]
            if width > 96:
                continue
            if mask | bit == (1 << len(slots)) - 1:
                best = min(best, (width, used)) if best else (width, used)
            else:
                heapq.heappush(ready, (end, mask | bit, used))
    if best:
        return tuple(text[a:b] for a, b in best[1])


def _spoken211(match):
    # Preserve original line locations and sentence polarity around a quotation.
    return re.sub(r"[^\r\n\v\f\x1c-\x1e\x85\u2028\u2029]", "│", match.group())


def _windows211(body):
    for n, line in enumerate(_QUOTES211.sub(_spoken211, body).splitlines(), 1):
        # Reported speech is not an assertion. Separate both sides of a quotation.
        for sentence in _SENTENCE211.split(line):
            if not sentence.strip() or _REVOKED211.search(_veto_text(sentence)):
                continue
            if re.search(r"[?？]|是否|能否|\bwhether\b", sentence, re.I):
                continue
            # A denial governs coordinated verbs unless a new statement or
            # explicit contrast starts. Do not treat "and" as an affirmation.
            if re.search(r"\band\b", sentence, re.I) and _NEGATIVE211.search(sentence):
                continue
            for part in _BREAK211.split(sentence):
                if part.count("|") > 2 and not re.search(r"\d|消耗|扣除|每|[被将会后]|\b(?:is|when|if)\b", part, re.I):
                    continue
                if part.strip():
                    yield (n,), part


def _positive211(name, part):
    effect = _EFFECT211.get(name)
    normalized = _veto_text(effect.sub("#", part) if effect else part)
    return not any(v.search(normalized) for v in _EXCLUSIONS211)


_RECOVERY_OWNER211 = re.compile(r"炮塔|炮台|\bturrets?\b", re.I)


def _domain211(name, part):
    if name == "definition.o:rhythm_timing":
        return not _REJECT_DOMAIN["rhythm.judge"].search(part)
    if name == "definition.o:cooldown_time":
        return not _RECOVERY_OWNER211.search(part)
    if name == "definition.o:invincibility_frames" and re.search(r"永久|\bpermanent(?:ly)?\b", part, re.I):
        return False
    if name == "definition.o:branching_dialogue":
        return not _REJECT_DOMAIN["story.branch"].search(part)
    if name == "definition.o:block":
        return not re.search(r"队友|友军|\b(?:ally|allied|friendly)\b", part, re.I)
    if name == "definition.o:territory_control":
        return not re.search(r"控制(?:台|器)|输入|\b(?:controls? (?:of )?(?:all )?input|controller|keyboard)\b", part, re.I)
    return True


# A negative reading only contests the evidence in its own clause. A separate
# positive witness on that line remains usable, even for the same definition.
_SPRINT211 = {"definition.o:dash", "definition.o:air_dash", "task.atom_dodge_hold"}
_SENSE_PAIRS211 = {
    "definition.o:damage_over_time": (
        re.compile(r"持续(?:保留|保存|存在|维持)|伤害(?:值|记录)?(?:会)?保留|\bdamage (?:is )?(?:kept|retained|persists)\b", re.I),
        re.compile(r"每秒|每回合|周期|反复扣|每隔|\b(?:each turn|per second|every \d+ seconds?)\b", re.I)),
    "definition.o:screen_shake": (
        re.compile(r"\b(?:sift\w*|sieve\w*|shovelful|gravel|separate sand|wash dirt)\b|筛沙|筛矿", re.I),
        re.compile(r"镜头|相机|\bcamera\b", re.I)),
    "definition.o:wall_jump": (
        re.compile(r"\b(?:over|toward[s]?|past|across)\b|越过|跳过", re.I),
        re.compile(r"\b(?:off|from|against)\b|蹬墙|借力", re.I)),
    "definition.o:hiding": (
        re.compile(r"躲(?:掉|避|开|过)|翻滚|滚动闪避|\b(?:barrel[- ]roll|dodge\w*|evad\w*)\b", re.I),
        re.compile(r"钻[进入]|躲入|藏在|藏身|躲进|躲在|\bhid(?:e|es|ing)\b", re.I)),
}


def _blocked211(row, text):
    name, fact = row[0].split("@")[0], row[-1]
    if row[3] in ("reviewed", "identifier", "work", "context"):
        return False
    if row[4] and _QUOTES211.search(text):
        # Require a complete independent witness, not words borrowed from
        # several sentences or an explicit denial outside reported speech.
        positions = fact.lines if fact else None
        valid = [p.casefold() for (n,), p in _windows211(text)
                 if (not positions or n in positions) and _positive211(name, p)]
        signals = [s.casefold() for s in row[4]]
        if fact and len(fact.lines) > 1:
            # Preserve the existing, verified multi-line continuation contract.
            valid = [" ".join(valid)]
        if any(all(s in q.group().casefold() for s in signals) for q in _QUOTES211.finditer(text)):
            if not any(all(s in part for s in signals) for part in valid):
                return True
        outside = _QUOTES211.sub(_spoken211, text).casefold()
        if any(s in text.casefold() and s not in outside for s in signals):
            return True
    if name == "definition.o:cooldown_time" and _RECOVERY_OWNER211.search(text):
        # Retain reviewed multi-line events. A single-line event must establish
        # its own subject before deduplication, via the local witness path.
        return not fact or len(fact.lines) != 2
    narrative = name in {"definition.o:branching_dialogue", "definition.g:dialogue-choice-consequences"}
    if not narrative and name not in _SPRINT211 and name not in _SENSE_PAIRS211:
        return False
    original = text.splitlines()
    clean = _QUOTES211.sub(_spoken211, text).splitlines()
    numbers = [n for n in fact.lines if 1 <= n <= len(clean)] if fact else range(1, len(clean) + 1)
    statements = [p for n in numbers for p in _SENTENCE211.split(clean[n - 1])]
    signals = [s.casefold() for s in row[4]]
    if name in _SPRINT211:
        return "冲刺" in signals and not any(
            "冲刺" in p and not _NEGATIVE211.search(p) and not re.search(r"业绩|赶工|销售目标", p)
            for s in statements for p in _BREAK211.split(s))
    relevant = [p for p in statements if all(w in p.casefold() for w in signals)]
    if not relevant:
        return any(clean[n - 1] != original[n - 1] and all(w in original[n - 1].casefold() for w in signals)
                   for n in numbers)
    related = [p for s in relevant for p in _BREAK211.split(s) if all(w in p.casefold() for w in signals)]
    if not related:
        # A physical object can span a sentence. A time modifier cannot
        # establish recurring damage across a change of event.
        if name == "definition.o:damage_over_time":
            return all(_SENSE_PAIRS211[name][0].search(p) for p in relevant)
        related = relevant
    if narrative:
        return related and all(_REJECT_DOMAIN["story.branch"].search(p) or _METADATA211.search(p)
                               or _NEGATIVE211.search(p) for p in related)
    adverse, positive = _SENSE_PAIRS211[name]
    return related and all(adverse.search(p) and not positive.search(p) for p in related)


def _natural211(body):
    seen = set()
    for numbers, part in _windows211(body):
        for name, slots in _ROLE_INDEX:
            if name in seen:
                continue
            signals = _witness211(part, slots)
            if signals and _positive211(name, part) and _domain211(name, part):
                seen.add(name)
                yield Evidence(name, "strong", numbers, signals,
                               "Related event roles in one local statement. Verify scope and conditions.")


class NaturalIndex(Index):
    def scoped(self, text, profile, level):
        prior = super().scoped(text, profile, level)
        kind, body, works = self.intent(text)
        if level != "L2" or profile != "D" or kind != "body" or not body or norm(body) in self.works:
            yield from prior
            return
        for row in prior:
            if not _blocked211(row, text):
                yield row
        if works or norm(body) in self.terms:
            return
        for fact in _natural211(text):
            ref = self.ids.get(fact.name)
            if ref:
                yield ref, 124, self.reader.nodes[ref]["title"], "behavior", list(fact.signals), None, fact


Index = NaturalIndex
