# All roles require disjoint witnesses in one assertion or a typed
# continuation. Never retain a fragment across requests. ADR-0044.
def composite_index(parent, rules):
    from evidence import Evidence
    from reader import norm

    def compile_role(value):
        return re.compile(value.replace("/", "|"), re.I)

    patterns = [("definition.c:" + key.removesuffix(":pairs"), [compile_role(role) for role in roles],
                 compile_role(resume), key.endswith(":pairs"))
                for key, *roles, resume in (line.split("|") for line in rules.strip().splitlines())]
    names = {name for name, _, _, _ in patterns}
    stop = re.compile(r"[；;|｜\t!！]|[，,]\s*(?=而|但|相机|镜头|界面|敌方|玩家|角色|系统[一二甲乙]|[甲乙丙丁])")
    sentence = re.compile(r"。|(?<=\.)\s+(?=[A-Za-z])")
    change = re.compile(r"另一|另外|其他|其它|换成|但是|例外|除非|改为|仅在|取消|退订|撤销订单|押金|修理费|维修费|运费|"
                        r"\b(?:another|other|instead|but|unless|except|cancel)\b", re.I)
    denied = re.compile(r"不(?:可|能|按|以|影响|决定|改变|算作|等于|限制|限量|阻塞|允许|需要|排队|采纳|使用|设|存在|考虑|实现|接受|处理|记录|退回|返还|会|应|再|"
                        r"采用|支持|保留|触发|冻结|出售|拒绝|限次|重置|消耗|扣时|停产|命中|算|成立)|"
                        r"并不|从不|并未|未曾|不作|未启用|没有|无需|禁止|忽略|排除|并非|无须|计划|拟定|"
                        r"建议|暂缓|待定|例如|示例|(?<!决定)是否|假设|反例|"
                        r"\b(?:not|never|no|without|example|planned|todo|ignore|disable[sd]?)\b", re.I)

    revoked = re.compile(r"不成立|未实现|未生效|不生效|不适用|已?废止|已?废除|作废|被取消|已移除|"
                         r"不再有效|仅供参考|暂不实现|\b(?:revoked|abolished|removed|obsolete)\b", re.I)

    def frames(text):
        previous = ""
        for number, raw in enumerate(text.splitlines(), 1):
            line = raw.strip()
            if not line or "?" in line or "？" in line:
                previous = ""
                continue
            for block, region in enumerate(stop.split(line)):
                if block:
                    previous = ""
                for part in sentence.split(region.removesuffix("。")):
                    part = part.strip()
                    if not part or change.search(part) or revoked.search(part):
                        previous = ""
                        continue
                    yield part, "", (number,)
                    if previous:
                        first, n = previous
                        yield first, part, tuple(sorted({n, number}))
                    previous = (part, number)

    def evidence_for(frame, roles, boundary, paired):
        spans = []
        for role in roles:
            match = next((m for m in role.finditer(frame)
                          if all(m.end() <= s.start() or m.start() >= s.end() for s in spans)), None)
            if not match:
                return
            spans.append(match)
        if paired:
            # Keep each condition adjacent to its own effect, in either
            # clause order. Reject swapping the two outcomes.
            if sorted(range(len(spans)), key=lambda i: spans[i].start()) not in ([0, 1, 2, 3], [2, 3, 0, 1]):
                return
            for condition, effect in (spans[:2], spans[2:]):
                if re.search(r"[,，。\n]", frame[condition.end():effect.start()]):
                    return
        lo, hi = min(m.start() for m in spans), max(m.end() for m in spans)
        if hi - lo > 104 or denied.search(frame[:hi]):
            return
        if boundary is not None and not lo < boundary < hi:
            return
        return tuple(dict.fromkeys(m.group() for m in spans))

    class CompositeIndex(parent):
        def scoped(self, text, profile, level):
            kind, body, works = self.intent(text)
            seen = set()
            for row in super().scoped(text, profile, level):
                if row[0].split("@")[0] in names and kind == "body" and norm(row[2]) != norm(body):
                    continue
                seen.add(row[0])
                yield row
            if level != "L2" or profile != "D" or kind != "body" or works or norm(body) in self.works:
                return
            for first, rest, numbers in frames(text):
                for name, roles, resume, paired in patterns:
                    ref = self.ids.get(name)
                    if not ref or ref in seen or rest and not resume.match(rest):
                        continue
                    frame = first + "\n" + rest if rest else first
                    words = evidence_for(frame, roles, len(first) if rest else None, paired)
                    if not words:
                        continue
                    node = self.reader.nodes[ref]
                    why = "Related behavior only. " + node["review_notes"][0]
                    proof = Evidence(name, "strong", numbers, words, why)
                    seen.add(ref)
                    yield ref, 129, node["title"], "behavior", list(words), None, proof
    return CompositeIndex
