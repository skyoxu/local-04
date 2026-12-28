"""Short typed search phrases only. Never infer gameplay from a hint. ADR-0044."""
import re

_HINT_TEXT = re.compile(r"[a-zA-Z0-9\u3400-\u9fff -]{3,96}")
_HINT_VETO = re.compile(
    r"不(?!符|匹配)|已失效|从未|未命中|例子|可能|否定|而非|仅供参考|"
    r"\b(?:other|deposit|repair|shipping|removed|rejecting|unlimited|invalid|false)\b", re.I)


_FRAME_VETO = re.compile(r"已(?:经)?失效|(?:规则|机制)失效|\b(?:invalid|deposit|repair|shipping|revoked)\b", re.I)


_EXPIRED_ACCESS = re.compile(r"(?:许可|资格|权限)(?:现|当前|目前|届时|现在|均|也|都|本轮){0,2}已经?失效")
_ASPECT = re.compile(r"(?:现已|已经|已|仍然|依旧|仍|继续|将|会|被|正在){1,4}(?=保留|清除|删除|撤销|重置|清空|丢弃)")


def _veto_text(text):
    # Normalize only for exclusions. Positive evidence must be an exact span.
    text = re.sub(r"(?<=[\u3400-\u9fff])[ -]+(?=[\u3400-\u9fff])", "", text)
    return re.sub(r"[ -]+", " ", text)


def _invalid_part(part, change, revoked):
    text = _veto_text(part)
    # A revoked permission is a game outcome, not a revoked rule. Only
    # mask that noun and predicate for this veto, never for role matching.
    return change.search(text) or revoked.search(text) or _FRAME_VETO.search(_EXPIRED_ACCESS.sub("#", text))


def _grid_roles(sentence, roles, matches):
    # A numbered gauge or attack range isn't a movement distance. Keep the
    # actual distance span even when a resource appears earlier in the line.
    if not all(matches):
        return matches
    # Keep unit and movement in the same phrase, including a distance
    # adjective before the verb. Reject gauges even without a comma.
    for unit in roles[1].finditer(sentence):
        before = sentence[max(0, unit.start() - 14):unit.start()]
        if re.search(r"(?:生命|体力|血量|能量|护盾|耐久|射程|瞄准|攻击|距离目标)(?:值|上限|最多|是|为|约|剩|[:： ])*$", before):
            continue
        for move in roles[0].finditer(sentence, max(0, unit.start() - 22), unit.end() + 17):
            if move.end() <= unit.start():
                between = sentence[move.end():unit.start()].strip()
                allowed = re.fullmatch(
                    r"(?:最多|不超过|不多于|至多|至少|上限|范围|距离|限制|为|是|可达|到|达|每次|每轮|每回合|"
                    r"力|正交|相邻|邻接|斜向|连通|四向|横竖|的|按|向|前|约|至|[:： ，,]|[0-9一二两三四五六七八九十]+[至到~])*",
                    between)
            else:
                between = sentence[unit.end():move.start()].strip()
                allowed = re.fullmatch(r"(?:的|内|上|可|进行|作|正交|相邻|斜向|四向|横竖|方向|范围|沿|按| )*", between)
            if allowed:
                return [move, unit, matches[2]]
    return [None]


def _hint_patterns(table):
    for line in table.splitlines():
        slug, *groups = line.split("|")
        veto = re.compile(groups.pop()[1:].replace("/", "|"), re.I) if groups[-1].startswith("!") else None
        if len(groups) != 3 or any(not part for group in groups for part in group.split("/")):
            raise ValueError("bad phrase roles")
        roles = []
        for group in groups:
            alternatives = []
            for term in sorted(group.split("/"), key=len, reverse=True):
                value = re.escape(term).replace(r"\ ", r"[- ]+")
                alternatives.append(r"\b" + value + r"\b" if term.isascii() else value)
            roles.append(re.compile("|".join(alternatives), re.I))
        yield "definition.c:" + slug, roles, veto


def _hint_words(text, roles):
    # Explicit actor changes break a list into unrelated claims.
    actors = re.findall(r"(?:^|[ -])((?:甲|乙|丙|丁|我|敌|己|对)方|玩家|敌人|角色[甲乙丙丁]|系统[一二甲乙]|"
                        r"(?:player|enemy|opponent|ally)\b)", text, re.I)
    if len({a.casefold() for a in actors}) > 1:
        return
    spans = []
    for pattern in roles:
        match = next((m for m in pattern.finditer(text) if
                      all(m.end() <= s.start() or m.start() >= s.end() for s in spans)), None)
        if match is None:
            return
        spans.append(match)
    lo, hi = min(m.start() for m in spans), max(m.end() for m in spans)
    # A list of facets must be compact. Prefer the tighter hint for a tie.
    if hi - lo <= 80:
        words = tuple(m.group() for m in sorted(spans, key=lambda m: m.start()))
        return words, sum(map(len, words)) * 10 // (hi - lo)


def phrase_index(parent, table):
    from evidence import Evidence
    from reader import norm
    rules = tuple(_hint_patterns(table))
    exclusions = (*parent.phrase_exclusions, _HINT_VETO, _FRAME_VETO)

    class PhraseIndex(parent):
        def scoped(self, text, profile, level):
            seen = set()
            for row in super().scoped(text, profile, level):
                seen.add(row[0])
                yield row
            if level != "L2" or profile != "D" or not _HINT_TEXT.fullmatch(text):
                return
            kind, body, works = self.intent(text)
            if kind != "body" or works or norm(body) in self.works:
                return
            # A trailing exception is not evidence. Require the other facets
            # to stand alone without using a negated price or action.
            body = re.sub(r" +(?:例外放行|不重复惩罚|不返还升级费)$", "", body)
            normalized = _veto_text(body)
            if any(rule.search(body) or rule.search(normalized) for rule in exclusions):
                return
            if not 2 <= len(body.split()) <= 14:
                return
            # Passive and aspect particles do not change which object is
            # cleared or retained. Normalize only for the opposite outcome.
            objects = _ASPECT.sub("", normalized)
            for name, roles, veto in rules:
                ref = self.ids.get(name)
                if not ref or ref in seen or veto and any(veto.search(t) for t in (body, normalized, objects)):
                    continue
                result = _hint_words(body, roles)
                if not result:
                    continue
                words, specificity = result
                if any(m.group() not in words for m in re.finditer(r"不符|不匹配", body)):
                    continue
                node = self.reader.nodes[ref]
                why = "Search facets only. No action or outcome established. " + node["review_notes"][0]
                proof = Evidence(name, "reference", (1,), words, why)
                # Below exact titles and behavioral proof, above generic fragments.
                yield ref, 86 + specificity, node["title"], "context", list(words), None, proof
    return PhraseIndex
