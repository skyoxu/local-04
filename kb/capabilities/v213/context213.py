"""Resolve explicit adjacent continuations without inventing evidence. ADR-0044."""
# A closed subject plus an explicit anaphor is required. The antecedent
# cannot have arguments of its own that would compete for ownership.
_ACTION213 = re.compile(
    r"(?:(?:(?:the )?(?:player|hero|character)|you)\s+(?:can\s+)?)?"
    r"(?:sprint(?:s|ing)?|dash(?:es|ing)?|run(?:s|ning)?|climb(?:s|ing)?|swim(?:s|ming)?|"
    r"roll(?:s|ing)?|cast(?:s|ing)? (?:a |the )?spells?|drive|driving|uses? (?:a |the )?(?:skill|ability))"
    r"|(?:(?:玩家|角色|英雄|你)(?:可以|能够|可|会)?)?"
    r"(?:奔跑|冲刺|跑步|疾跑|攀爬|翻滚|游泳|施法|释放法术|使用技能|驾驶|飞行)", re.I)
_COST213 = re.compile(
    r"(?:it|this (?:action|ability|skill|spell|move|maneuver))\s+"
    r"(?P<en>costs?|drains?|uses? up|consumes?|spends?)\s+"
    r"(?:(?:\d+(?:\.\d+)?%?|one|two|three|some)\s+(?:points? of )?)?(?:stamina|fuel|mana|mp|energy)"
    r"|(?:该|此|这个|这一|这种)(?:动作|行为|操作|技能|法术|移动)(?:会|将)?"
    r"(?P<zh>消耗|扣除|花费|耗费)\s*(?:[两一二三四五六七八九十百]+|\d+(?:\.\d+)?%?)?\s*点?\s*"
    r"(?:体力|耐力|燃料|油量|汽油|法力|魔力|蓝量|魔能|能量)", re.I)
_END213 = re.compile(r"[.。！!]$")


_SHIELD213 = re.compile(
    r"(?:(?:the player|you|the hero) (?:gains?|raises?|has|have|equips?) )?(?:a |the )?(?:shield|barrier)"
    r"|(?:(?:玩家|角色|英雄)(?:获得|举起|装备|拥有))?(?:一个|一层)?(?:护盾|屏障)", re.I)
_ABSORB213 = re.compile(
    r"(?:it|this shield|this barrier)\s+(?P<en>absorbs?|soaks? up)\s+\d+(?: points? of)? damage"
    r"|(?:它|该护盾|此护盾|这层护盾|该屏障)(?:会|可)?(?P<zh>吸收|抵消)\s*\d+\s*点?伤害", re.I)


def _agrees213(left, right):
    if re.search(r"\bspell\b|法术", right, re.I):
        return bool(re.search(r"\bspells?\b|施法|法术", left, re.I))
    if re.search(r"\b(?:skill|ability)\b|技能", right, re.I):
        return bool(re.search(r"\b(?:skill|ability)\b|技能", left, re.I))
    if re.search(r"\b(?:move|maneuver)\b|移动", right, re.I):
        return bool(_WORDS212["exert"].search(left) or _WORDS212["drive"].search(left))
    return True


def _joint213(index, left, right):
    match = None
    if _ACTION213.fullmatch(left) and _agrees213(left, right):
        match = _COST213.fullmatch(right)
    elif _SHIELD213.fullmatch(left):
        match = _ABSORB213.fullmatch(right)
        if match and not re.match(r"it\b|它", right, re.I):
            noun = _WORDS212["shield"].search(right)
            if not noun or noun[0].casefold() not in left.casefold():
                return
    if not match or any(all(int(d) == 0 for d in group if d.isdecimal())
                        for group in re.findall(r"\d+(?:\.\d+)?", right)):
        return
    if match["en"] and not left.isascii() or match["zh"] and left.isascii():
        return
    right = right[match.start("en" if match["en"] else "zh"):]
    # Keep only complete event frames supported by this view. Joining here
    # is internal to frame recognition. Never submit synthetic query text.
    clause = left + " " + right
    yield from _ground212(index.routes212, clause)
    for fact in _natural211(clause):
        ref = index.ids.get(fact.name)
        if ref:
            yield ref, fact


_QUALIFIER213 = re.compile(
    r"(?:unless|except|if|when|while|but|only|provided|instead|without|until|during)\b|"
    r"除非|如果|仅当|只在|只有|但|否则|除了|例外|直至|而非|而不是|才会", re.I)


def _continuations213(index, block, start):
    for n, (a, b) in enumerate(zip(block, block[1:]), start):
        if n > start and not _END213.search(block[n-start-1].strip()):
            before = block[n-start-1].strip()
            if _NEGATIVE211.search(before) or _QUALIFIER213.search(before) or re.search(
                    r"不能|无法|不可|不能够|\b(?:cannot|not|never|no)\b", before, re.I):
                continue
        following = n - start + 2
        if (following < len(block) and not _END213.search(b.strip())
                and not _LIST213.match(block[following].lstrip())):
            continue
        if len(a) + len(b) + 1 > 96:
            continue
        left = _END213.sub("", _LIST213.sub("", a.strip()))
        right = _END213.sub("", b.strip())
        for ref, fact in _joint213(index, left, right):
            if not all(w in left or w in right for w in fact.signals):
                continue
            if not all(any(w in line for w in fact.signals) for line in (left, right)):
                continue
            proof = replace(fact, lines=(n, n + 1), reason="Explicit continuation. Verify conditions and cost.")
            yield ref, 121, index.reader.nodes[ref]["title"], "behavior", list(proof.signals), None, proof


_MEASURED213 = re.compile(
    r"(?P<action>消耗|花费|吸收|抵消|扣除|耗费|"
    r"\b(?:costs?|consumes?|drains?|spends?|absorbs?|soaks? up|uses? up))\s*"
    r"(?P<quantity>\d+(?:\.\d+)?)\s*%?\s*(?:点|points? of )?\s*"
    r"(?:体力|耐力|法力|魔力|能量|蓝量|魔能|伤害|油量|汽油|燃料|"
    r"(?:mana|mp|energy|fuel|gasoline|petrol|stamina|damage)\b)", re.I)


def _measured213(match):
    # Exclude only the zero-valued predicate, before deduplication, so
    # another action on this line or a later line can still be witnessed.
    if any(int(d) for d in match["quantity"] if d.isdecimal()):
        return match[0]
    return ";" + " " * (len(match[0]) - 1)


class DocumentIndex(GraphEventIndex):
    def scoped(self, text, profile, level):
        if level != "L2" or profile != "D" or PREFIX.match(text):
            yield from super().scoped(text, profile, level)
            return
        for start, block in _blocks213(text):
            segment = "\n".join(block).strip()
            if segment != text and PREFIX.match(segment):
                # A nested label is not a top-level lookup command.
                segment = "- " + segment
            visible = _MEASURED213.sub(_measured213, segment)
            for row in super().scoped(visible, profile, level):
                if row[3] == "reviewed" and visible != text:
                    continue
                fact = row[-1]
                if fact and start != 1:
                    fact = replace(fact, lines=tuple(n + start - 1 for n in fact.lines))
                    row = (*row[:-1], fact)
                yield row
            if len(block) > 1:
                kind, body, works = self.intent(segment)
                if kind == "body" and not works and norm(body) not in self.terms and norm(body) not in self.works:
                    yield from _continuations213(self, block, start)


Index = DocumentIndex
