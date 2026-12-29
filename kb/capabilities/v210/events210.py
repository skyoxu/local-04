"""Additional event witnesses for the D profile. ADR-0043/0044."""
from evidence import CLAUSE, Evidence

_COUNT = r"(?:[1-9][0-9]{0,3}|[一二两三四五六七八九十百]+)"
_QUANTITY = r"(?:[1-9][0-9]{0,3}|one|two|three|four|five|six|seven|eight|nine|ten)"
_TIME = r"(?:seconds?|turns?|ticks?|rounds?)"
_PULSE = rf"(?:every (?:{_QUANTITY} )?{_TIME}|at {_QUANTITY} {_TIME} intervals?)"
_EFFECT = r"(?:毒素|中毒|诅咒|灼烧|流血|腐蚀)"
_UNIT = r"(?:角色|玩家|勇士|目标|敌人|英雄|单位|受害者)"
_LOSS_EN = re.compile(
    rf"(?:the |a )?(venom|poison|curse|bleeding|burning|acid) (saps|drains) "
    rf"((?:{_QUANTITY} )?(?:hit points?|hp|health))"
    rf"(?: from (?:its |the |a )?(?:victim|player|target|hero|enemy))? ({_PULSE})[.!]?", re.I)
_LOSS_ZH = re.compile(
    rf"(?:(?:只要|当)?({_EFFECT})(?:还没解除|尚未解除|未解除|期间|生效时)?[，,]?|({_UNIT})(?:受到)?({_EFFECT})[，,]?)"
    rf"(?(2)(?:\2)?|(?:{_UNIT})?)(每(?:过|隔)?{_COUNT}(?:秒|回合|帧))(?:便|就|会)?(少|失去|损失|掉)({_COUNT}(?:点|格|滴)?(?:血量?|生命值?))[。！]?")
_BLAST = re.compile(
    r"(?:我方|己方|玩家的)?(爆炸|爆破|炮弹爆炸)(?:范围|半径|区域)内的?"
    r"(同伴|队友|友军|友方单位)(?:也|同样)?(可能|会|有可能)(被炸伤|受到伤害|受伤|被波及受伤)[。！]?")
_REFUND = re.compile(
    r"(取消|撤销)(?:正在|处于)?(在建|在制|建造中|生产中|制造中)的?(订单|任务)"
    r"(?:后|时)?[，,]?(?:将|会|可)?(全额|全部)(返款|退款|退还预付款|返还预付款|退回货款)[。！]?")
_ATTRACTION = re.compile(
    r"(?:(?:a|an|the) )?(?:(?:invisible|radial|mysterious) )?(attraction|force) "
    r"(pulls|draws) ((?:loose |nearby )?(?:objects|particles|debris|bodies)) "
    r"(?:towards?|to|into) (?:the |a |its )?(core|cent(?:er|re))[.!]?", re.I)
_GUN = r"(?:炮塔|炮台|火炮|大炮)"
_SHOT = re.compile(rf"(({_GUN})[ -]?#?[0-9]+) *(发射|射击|开火)(?:了)?(导弹|火箭弹?|炮弹|子弹)?[。！]?")
_AGAIN = re.compile(
    rf"((?:{_GUN}[ -]?#?[0-9]+|(?:该|此|上述|同一座?){_GUN})) *(?:必须|需要|需)?(等待|等候) *"
    rf"({_COUNT} *(?:秒|回合|帧)) *(?:后)?(才能|才可)(?:再次|重新)(发射|射击|开火)(导弹|火箭弹?|炮弹|子弹)?[。！]?")
_NOT_HURT = re.compile(r"(?:未曾?|没有|并未|不会|不可能|并不|免于|无需)(?:被)?(?:炸伤|受伤|受(?:到)?(?:任何|一点|丝毫)?伤害)")
_OTHER = re.compile(r"^(?:而|随后)?(?:另(?:外)?一[名个位只]?|其他|不同的|另一方的)"
                    r"(?:角色|玩家|勇士|队友|英雄|敌人|单位|目标)")


def _witness(name, match, reason, offset, *, weak=False):
    words = tuple(dict.fromkeys(s for s in match.groups() if s))
    lines = (offset + 1,)
    return Evidence("definition." + name, "reference" if weak else "strong", lines, words, reason)


def _extra_events(body, offset):
    # Only complete assertions. Never trim away a suffix, exception or subject change.
    for name, pattern, reason in (
        ("o:damage_over_time", _LOSS_EN, "A status drains health at repeated intervals."),
        ("o:damage_over_time", _LOSS_ZH, "Repeated health loss under a continuing condition."),
        ("o:friendly_fire", _BLAST, "Allies are exposed to blast damage. The outcome is not guaranteed."),
        ("c:queue_refund", _REFUND, "Cancelling an active order returns the full payment."),
        ("o:gravity", _ATTRACTION, "An inward pull alone does not establish the source of the force."),
    ):
        match = pattern.fullmatch(body)
        if match:
            yield _witness(name, match, reason, offset, weak=pattern is _ATTRACTION)


def _shot_pair(lines, offset):
    for i, (first, second) in enumerate(zip(lines, lines[1:])):
        shot, again = _SHOT.fullmatch(first), _AGAIN.fullmatch(second)
        if not shot or not again or shot[3] != again[5]:
            continue
        if shot[4] and again[6] and shot[4] != again[6]:
            continue
        if (_identity(again[1]) != _identity(shot[1])
                and not re.fullmatch(r"(?:该|此|上述|同一座?)" + shot[2], again[1])):
            continue
        signals = tuple(dict.fromkeys(s for s in (*shot.groups(), *again.groups()) if s))
        return Evidence("definition.o:cooldown_time", "strong", (offset + i + 1, offset + i + 2), signals,
                        "The same numbered source waits before repeating its action.")


def _identity(name):
    return re.sub(r"[ #\-]", "", name)


def _reserve_pairs(lines):
    """Only block the affected spend/restore pair. Unrelated lines can still qualify."""
    spans = set()
    named = re.compile(r"(?:角色|玩家|勇士|队友|英雄|敌人|单位|目标)[ -]?#?(?:[0-9]+|[甲乙丙丁])")
    parts = [(i, p.strip()) for i, line in enumerate(lines)
             for p in re.split(r"[,，。；;]", line) if p.strip() and p.strip() not in ("休息后", "停下后")]
    for (i, spent), (j, recovered) in zip(parts, parts[1:]):
        if j > i + 1 or not re.search(r"(?:消耗|扣除|耗费).{0,6}(?:体力|耐力)", spent):
            continue
        if not (re.search(r"恢复|回复|补充", recovered) and re.search(r"体力|耐力", recovered)):
            continue
        a, b = named.search(spent), named.search(recovered)
        if _OTHER.match(recovered) or (a and b and _identity(a[0]) != _identity(b[0])):
            spans.update((i, j))
    return spans


def _conflict(row, lines, offset):
    fact = row[-1]
    if not fact or len(fact.lines) != 2:
        return False
    if not offset < fact.lines[0] < fact.lines[1] <= offset + len(lines):
        return True
    first, second = (lines[n - offset - 1] for n in fact.lines)
    if not re.match(_GUN + r"[ -]?#?[0-9]", first):
        return False
    # Legacy continuation checks the source, but not the subsequent action.
    return _shot_pair((first, second), 0) is None


def _parts(body):
    for part in CLAUSE.split(body):
        yield from re.split(r"[,，]\s*(?=(?:敌人|守卫|对手|队友|友军))", part)


def _denied_injury(row, body, lines, offset):
    fact = row[-1]
    if fact and len(fact.lines) == 1 and offset < fact.lines[0] <= offset + len(lines):
        body = lines[fact.lines[0] - offset - 1]
    parts = [s for s in _parts(body) if any(w in s for w in row[4])]
    return any(_NOT_HURT.search(s) for s in parts) and not any(
        not _NOT_HURT.search(s) and all(w in s for w in row[4]) for s in parts)


class EventIndex(Index):
    def scoped(self, text, profile, level):
        rows = super().scoped(text, profile, level)
        if level != "L2" or profile != "D":
            yield from rows
            return
        kind, body, works = self.intent(text)
        if kind != "body" or not body or norm(body) in self.works:
            yield from rows
            return
        offset = text[:len(text) - len(text.lstrip())].count("\n")
        lines = [s.strip() for s in body.splitlines()]
        events = {} if works else {fact.name: fact for fact in _extra_events(body, offset)}
        pair = None if works else _shot_pair(lines, offset)
        if pair:
            events[pair.name] = pair
        separate = _reserve_pairs(lines)
        for row in rows:
            name = row[0].split("@")[0]
            if name == "definition.o:stamina" and separate and row[3] in ("behavior", "context"):
                if not row[-1] or any(n - offset - 1 in separate for n in row[-1].lines):
                    continue
            if name == "definition.o:cooldown_time" and _conflict(row, lines, offset):
                continue
            if name == "definition.o:friendly_fire" and _denied_injury(row, body, lines, offset):
                continue
            # A term frame can outrank the original weak event. Reject that
            # specific upgrade, leaving explicit gravity assertions untouched.
            if (name == "definition.o:gravity" and row[3] == "behavior" and not row[-1]
                    and any(s.casefold() == "attraction" for s in row[4])
                    and not any(re.search(r"\bgravit\w*", p, re.I)
                                and all(w.casefold() in p.casefold() for w in row[4]) for p in _parts(body))):
                continue
            yield row
        for name, fact in events.items():
            ref = self.ids.get(name)
            if ref:
                weak = fact.strength == "reference"
                yield (ref, 66 if weak else 130, self.reader.nodes[ref]["title"],
                       "context" if weak else "behavior", list(fact.signals), None, fact)


Index = EventIndex
