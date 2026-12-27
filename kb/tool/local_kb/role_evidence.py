"""Require bounded action-object evidence, excluding observers and UI labels. ADR-0063."""
import re

if __package__:
    from .chain_evidence import Sequences
else:
    from chain_evidence import Sequences


COMPETITION = re.compile(r"足球|篮球|比赛阶段|联赛|球队|进球|球门|球场|比分领先|赛季")
LABEL = re.compile(r"裁判(?=AI|机器人|模型|系统)|(?<=AI)裁判|比分(?=板|显示|面板)|"
                   r"(?<=实时)比分|(?<=显示)比分|(?<=查看)比分|(?<=记分员)比分",re.I)
LOCATION = re.compile(r"\b(?:are|visit|nearby|these|different|several|many|various|the)"
                      r"\s+(places)\b(?=\s+(?:on|in|around|to|of|you|where)\b)",re.I)
NOT_ACTION = re.compile(r"(?i)\b(?:spectators?|audience|replays?|cutscenes?|trailers?|"
                        r"tooltip|poll|popularity|watch a movie|example only|mockup)\b|"
                        r"旁观者|观众|战斗录像|回放|宣传片|演示视频|示意图|头像|皮肤预览|假设|举例")
OTHER_ACTOR = re.compile(r"(?i)\b(?:enemy ai|the ai|enemies|opponent|npc|boss)"
                         r"\s+(?:select|order|direct|command|deploy|choose|spend|play|draw|issue)"
                         r"|(?:敌人|敌方|对手|怪物|首领|系统)[^。；，！？\n]{0,10}(?:选择|下令|指挥|出牌|调度|派遣|控制)")
CROSS = re.compile(r"(?i)\b(?:unrelated|whereas|meanwhile|but|except|in contrast|or instead)\b"
                   r"|同时另一|另外|而非|并非|不直接|无关|另一组|其他角色|另一个")
DIRECT = re.compile(r"(?i)\b(?:issue orders|order units|command units|command the squad|"
                    r"direct control|directly control|manual control)\b|手动控制|实时指挥|下达指令|命令部队")


DEFERRED = re.compile(r"远期|未来|暂不|不做|不含|不支持|不考虑|不提供|预留|暂缓|未计划|可选项|后续版本|尚未|非联机|不实现")


def redact(text,online):
    """Keep offsets. A scorekeeper's display and a location noun cannot issue commands."""
    spans = []
    for term in online:
        for hit in re.finditer(re.escape(term),text):
            before = re.split(r"[。！？；\n，,]",text[max(0,hit.start()-48):hit.start()])[-1]
            after = re.split(r"[。！？；\n，,]",text[hit.end():hit.end()+24])[0]
            if DEFERRED.search(before) or re.match(r"[\s(（:：/]*(?:远期|未来|预留|暂缓|未实现)",after):
                spans.append(dict(start=hit.start(),end=hit.end(),reason="deferred_online"))
    judge = re.compile("裁判") if re.search("裁判AI|AI裁判|裁判系统|裁判模型",text,re.I) else None
    marks = {m.span():m for m in LABEL.finditer(text)}
    if judge:
        marks.update({m.span():m for m in judge.finditer(text)})
    for hit in marks.values():
        if not COMPETITION.search(text[max(hit.start()-96,0):hit.end()+96]):
            spans.append(dict(start=hit.start(),end=hit.end(),reason="scorekeeping"))
    for hit in LOCATION.finditer(text):
        spans.append(dict(start=hit.start(1),end=hit.end(1),reason="location_noun"))
    if re.search(r"(?i)\bcommander of (?:a|an|the|your) (?:\w+ ){0,2}(?:ship|starship)\b",text):
        for hit in re.finditer(r"(?i)\bcommander\b",text):
            if not DIRECT.search(text[max(0,hit.start()-128):hit.end()+128]):
                spans.append(dict(start=hit.start(),end=hit.end(),reason="ship_title"))
    if not spans:
        return text,[]
    buf = list(text)
    for piece in spans:
        a,b = piece["start"],piece["end"]
        buf[a:b] = " "*(b-a)
    return "".join(buf),spans


def relevant(rule,fragment,slots):
    if rule["id"]=="watch_party" and not AUTOMATED.search(fragment):
        return False
    if NOT_ACTION.search(fragment) or CROSS.search(fragment):
        return False
    if rule["agency"]=="player" and OTHER_ACTOR.search(fragment):
        return False
    for a,b,distance in rule["links"]:
        left,right = sorted((slots[a],slots[b]),key=lambda v:v["offset"])
        if right["offset"]-left["offset"]-len(left["term"])>distance:
            return False
    return True


class Relations(Sequences):
    def proof(self,idx,text,fragment,start):
        # A repeated term may refer to an earlier step, e.g. watching before a recording.
        rule = self.rules[idx]
        for _ in range(6):
            proof = super().proof(idx,text,fragment,start)
            if not proof:
                return
            slots = {e["slot"]:e for e in proof}
            if relevant(rule,fragment,slots):
                return proof
            first = proof[0]
            advance = first["offset"]+len(first["term"])-start
            fragment,start = fragment[advance:],start+advance

    def detect(self,rows,text):
        for rule,hit in super().detect(rows,text):
            slots = {point["slot"]:point for point in hit["evidence"]}
            start = hit["start"]
            region = text[start:hit["end"]]
            if not relevant(rule,region,slots):
                continue
            hit["agency"] = rule["agency"]
            if "question" in rule:
                hit["question"] = rule["question"]
                hit["compared_to"] = rule["key"]
            # Stronger than a single named genre, capped to protect existing explicit priorities.
            hit["weight"] = hit["score"] = min(14,hit["weight"]+3)
            yield rule,hit


WEAK = {
    "items/orders": {"runs","run","select","selects","battle","fights","fight","选择","战斗","配置","攻击"},
    "items/grid_explore": {"选择","回合","一个","选择一个"},
    "items/platform_jump": {"选择","到下","选择一个"},
    "items/run_build": {"选择","随机","选择一个","一个"},
}
AUTOMATED = re.compile(
    r"(?i)(?:自动|自行|托管)(?:进行|持续|开始|结算)?(?:战斗|作战|出战|交战|攻击)|"
    r"(?:战斗|作战|交战|攻击)(?:将|由系统)?(?:自动|自行)(?:进行|执行|结算)|"
    r"\b(?:fight|attack|battle|combat|fights|attacks|battles)"
    r"(?: (?:runs?|plays? out|is resolved|proceeds?|executes?|run|resolve))?"
    r"(?: (?:entirely|fully|completely))? (?:automatically|on their own)\b|"
    r"\b(?:automatically|auto|autonomous)[ -](?:fight|attack|battle|combat|battler)s?\b|"
    r"\b(?:runs?|plays? out) (?:entirely |fully )?automatically\b[^.!?\n]{0,80}"
    r"\b(?:watch|watches|observe|observes) (?:the )?(?:battle|fight|combat)\b")


ROSTER = re.compile(r"(?i)\b(?:select|choose|pick)s? (?:your |the )?(?:hero(?:es)?|party|lineup)\b"
                    r"|(?:选择|挑选|配置)(?:英雄|阵容|出战角色)")


class ActionIndex:
    """Reject ungrounded lexical combinations before suggestions or pairings are built."""
    def __init__(self,base):
        self.base = base

    def search(self,text,expanded):
        for key,item in self.base.search(text,expanded):
            if key in WEAK:
                signals = {text[a:b].lower() for a,b in item["spans"]}
                if signals and signals<=WEAK[key]:
                    if key!="items/orders" or (not DIRECT.search(text) and
                            (AUTOMATED.search(text) or ROSTER.search(text))):
                        continue
            yield key,item
