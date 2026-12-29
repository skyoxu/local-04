"""Event ownership, direction and projection into the existing reader. ADR-0044."""
_REPORTED212 = re.compile(r"‘[^’]*(?:’|$)|“[^”]*(?:”|$)|「[^」]*(?:」|$)|『[^』]*(?:』|$)|"
                          r'"[^"]*(?:"|$)|'r"(?<!\w)'[^'\n]*(?:'(?!\w)|$)|\x60[^\x60]*(?:\x60|$)")
_NOISE212 = re.compile(
    r"台词|示例|假设|指针|演示视频|文本|音效|美术|不再|禁止|拒绝|无需|无须|未能|不能|无法|消除效果|而非|"
    r"\b(?:would|might|hypothetical|example|text|tooltip|animation|nothing|instead|without|"
    r"neither|never|not|cannot|no|audio|video|cursor|footage|loading|cutscene|mock|disabled|cancelled)\b", re.I)
_SEPARATE212 = re.compile(
    r"[,，|｜│\t；;。!?？！]|(?:\.)(?!\d)|(?<!\d)[.]|但是|同时|而且|然而|期间|而是|另一边|或是|"
    r"\b(?:while|whereas|but|although|or|otherwise|yet|unless|however|meanwhile|except)\b", re.I)
_ACTOR212 = re.compile(
    r"角色|玩家|队友|敌人|首领|怪物|坐骑|炮塔|士兵|友军|主角|单位|商人|敌军|"
    r"\b(?:players?|companions?|enem(?:y|ies)|monsters?|all(?:y|ies)|boss|mounts?|turrets?|soldiers?|"
    r"heroes|hero|merchants?|npc|guards?|squadmates?|they|she|he|we|you|it)\b", re.I)
_MITIGATE212 = re.compile(
    r"减伤|抵消|吸收|减免|免疫|格挡|防御|防护|抵挡|(?:下降|降低|减少|衰减|削减)(?:受到的|所受)?(?:攻击)?伤害|伤害(?:值)?(?:下降|降低|减少|衰减|削减)|治疗|恢复|减半|加成|"
    r"\b(?:less|reduced?|reduces|reducing|reduction|decreases?|decreased|drops?|lower|receive less|mitigat\w*|resist\w*|prevents?|"
    r"protect\w*|halv\w*|immune|absorbs?|heals?|shields?|bonus|boost\w*|resistance)\b", re.I)
_IMPACT212 = re.compile(
    r"造成|击中|受伤|受到|扣血|损失|损伤|命中|伤害(?:所有|附近|范围内|周围)|"
    r"\b(?:deals?|dealt|inflicts?|damages|damaged|hurts?|strikes?|hits?|lose[sd]?|takes?|receive[sd]?|impact|collision|detonation|explosion)\b", re.I)
_RESOURCE212 = {"gear.repair", "resource.spend", "resource.exert"}


def _segments212(text):
    # Resolve shared negation before breaking coordinated phrases; never
    # complete a missing argument from a separate cell or an attributed quote.
    for n, line in enumerate(_REPORTED212.sub(_spoken211, text).splitlines(), 1):
        for sentence in _SENTENCE211.split(line):
            if re.search(r"[?？]|是否|能否|\bwhether\b", sentence, re.I):
                continue
            if _REVOKED211.search(_veto_text(sentence)):
                continue
            for scope in re.split(r"\b(?:but|however|yet)\b|\u4f46\u662f|\u7136\u800c|\u800c\u662f", sentence, flags=re.I):
                if re.search(r"\b(?:unless|except)\b|\u9664\u975e|\u4f8b\u5916", scope, re.I):
                    continue
                if re.search(r"\b(?:cannot|never|not|neither|without|no)\b|\u4e0d\u51c6|\u65e0\u6cd5|\u4e0d\u80fd|\u4e0d\u53ef|\u7981\u6b62", scope, re.I):
                    continue
                if _NEGATIVE211.search(scope) and re.search(r"[,\uff0c]|\b(?:and|or)\b|\u6216\u8005|\u4ee5\u53ca", scope, re.I):
                    continue
                for part in _SEPARATE212.split(scope):
                    if not part.strip() or _NOISE212.search(part):
                        continue
                    # Repair is an exclusion for other frames. Only a verified
                    # repair predicate may consume it; retain all other vetoes.
                    if not _positive211("", re.sub(r"\brepair\b", "#", part, flags=re.I)):
                        continue
                    yield n, part


_PASSIVE212 = re.compile(r"\b(?:chased|pursued|hunted|followed)\s+by\b|\u88ab|\u906d\u5230|\u53d7\u5230|\u8ba9\u5176", re.I)
_INVERTED212 = re.compile(r"\b(?:before|prior to|without)\b|\u4e4b\u524d|\u4ee5\u524d|\u524d(?:\u5373|\u4fbf|\u5c31|\u5df2|\u89e3\u9501|\u5f00\u653e|\u5f00\u542f)", re.I)
_TIME_BOUND212 = re.compile(r"\u79d2\u5185|\u5206\u949f\u5185|\u56de\u5408\u5185|\b(?:within|under|at most|before)\b", re.I)


def _direction212(key, phrase, sequence):
    if key == "progress.gate":
        if _INVERTED212.search(phrase):
            return False
        if sequence[0] == "unlock":
            return bool(re.search(r"\b(?:if|after|by|once|upon|when|requires?)\b|\u9700\u8981|\u8981\u6c42|\u4e4b\u540e|\u6761\u4ef6", phrase, re.I))
    if key == "ai.pursue":
        return not _PASSIVE212.search(phrase)
    if key == "time.deadline" and "deadline" in sequence:
        return bool(_TIME_BOUND212.search(phrase))
    return True


def _coherent212(key, part, spans, roles, sequence):
    if not _direction212(key, part, sequence):
        return False
    if key != "gear.repair" and not _positive211("", part):
        return False
    between = " ".join(part[left[1]:right[0]] for left, right in zip(spans, spans[1:]))
    if key == "session.revive":
        noun = _WORDS212["ally"]
        if noun.fullmatch(part[slice(*spans[0])]):
            if not re.search(r"\u88ab|\u83b7\u6551|\b(?:is|are|was|were|gets?|be)\b", between, re.I):
                return False
            verb = part[slice(*spans[-1])]
            if verb.isascii() and not verb.casefold().endswith("ed"):
                return False
            if _ACTOR212.search(part[spans[-1][1]:]):
                return False
        elif re.search(r"\u88ab|\b(?:by|from)\b", between, re.I):
            return False
    # An offered choice has a presenter and one selecting actor. Only the
    # user performing the choice is licensed as a second subject.
    if key == "run.pick":
        choice = part[spans[0][1]:spans[-1][0]]
        if re.search(r"\band\b", choice, re.I) and not re.search(
                r"\b(?:appear|offered|available|displayed|shown) and (?:the player |you )?(?:can )?(?:choos|pick|select)",
                choice, re.I):
            return False
        between = re.sub(r"\b(?:the )?(?:player|you)\b|玩家", "", between, count=1, flags=re.I)
    if _ACTOR212.search(between) or re.search(r"并且|以及|另外|\b(?:then|also)\b", between, re.I):
        return False
    if key != "run.pick" and re.search(r"\band\b", between, re.I):
        return False
    if key in _RESOURCE212 and roles["credit"]:
        return False
    if key == "time.cooldown":
        if not _domain211("definition.o:cooldown_time", part):
            return False
        if not roles["again"] and not re.search(r"间隔|間隔|每隔|\b(?:between|intervals?)\b", part, re.I):
            return False
    if key == "social.affinity" and roles["down"]:
        return False
    return True


def _ground212(routes, text):
    best = {}
    for line, part in _segments212(text):
        roles = {k: [m.span() for m in matcher.finditer(part)] for k, matcher in _WORDS212.items()}
        for first, paths in routes.items():
            if not roles[first]:
                continue
            for ref, key, rest in paths:
                if not all(roles[x] for x in rest):
                    continue
                for spans in _ordered212(roles, first, rest):
                    if _coherent212(key, part, spans, roles, (first, *rest)):
                        signals = tuple(part[a:b] for a, b in spans)
                        pick = (-len(spans), spans[-1][1] - spans[0][0], line, signals)
                        if ref not in best or pick < best[ref]:
                            best[ref] = pick
    for ref, (_, _, line, signals) in sorted(best.items()):
        yield ref, Evidence(ref.split("@")[0], "strong", (line,), signals,
                            "Same-event roles support a related definition. Check the stated conditions.")


_AREA212 = "definition.o:area_of_effect_attack"
_AREA_ROLES212 = dict(_ROLE_INDEX)[_AREA212]


def _direct_harm212(body):
    """Select after checking effect direction, including later independent events."""
    for line, part in _segments212(body):
        for fragment in re.split(r"\u5e76\u4e14|\u4ee5\u53ca|\band\b", part, flags=re.I):
            if not _positive211(_AREA212, fragment) or _MITIGATE212.search(fragment):
                continue
            if not _IMPACT212.search(fragment):
                continue
            signals = _witness211(fragment, _AREA_ROLES212)
            if signals:
                return Evidence(_AREA212, "strong", (line,), signals,
                                "Area and damaging effect belong to the same local action.")


class GraphEventIndex(Index):
    def __init__(self, reader):
        super().__init__(reader)
        self.routes212 = _bind212(reader.view)

    def scoped(self, text, profile, level):
        previous = super().scoped(text, profile, level)
        if level != "L2" or profile != "D":
            yield from previous
            return
        kind, body, works = self.intent(text)
        if kind != "body" or not body or works or norm(body) in self.works or norm(body) in self.terms:
            yield from previous
            return
        for row in previous:
            if (row[0].split("@")[0] == "definition.o:chase" and row[3] == "behavior"
                    and _PASSIVE212.search(text)):
                # Re-admit independent active events below. The old evidence
                # model did not distinguish passive pursuit from active pursuit.
                continue
            if row[0].split("@")[0] == _AREA212 and row[3] == "behavior":
                fact = _direct_harm212(text)
                if fact:
                    yield (*row[:4], list(fact.signals), row[5], fact)
                continue
            yield row
        for ref, fact in _ground212(self.routes212, text):
            yield ref, 127, self.reader.nodes[ref]["title"], "behavior", list(fact.signals), None, fact


Index = GraphEventIndex
