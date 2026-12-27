"""Scan headings and bounded local action evidence without changing source coordinates. ADR-0059."""
from collections import defaultdict
import re

if __package__:
    from .concept_index import LINK, UNSET
    from .semantic import affirmed, evidence
else:
    from concept_index import LINK, UNSET
    from semantic import affirmed, evidence


HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.{1,200})$")
NUMBERED = re.compile(r"^(?:\d+(?:\.\d+)*[.)、]?|[IVX]+[.)]|第.{1,6}[章节])\s*(.+)$")
CORE = re.compile(r"\b(?:core (?:gameplay|loop|mechanics?|game loop)|main gameplay|gameplay loop|"
                  r"game loop|high concept|key mechanics?)\b|核心(?:玩法|循环|机制|规则|操作)|主要玩法", re.I)
PLAY = re.compile(r"\b(?:rules?|gameplay|(?:game|movement|combat) mechanics|controls?|actions?|"
                  r"win conditions?|objectives?|goals?|scoring|victory|defeat|how to play|game over|"
                  r"input|interactions?|abilities|combat|player movement|player skills)\b"
                  r"|玩法|规则|操作|结算|操控|胜负|胜利|失败条件|目标|战斗|输入|交互|游戏机制|得分|技能", re.I)
OTHER = re.compile(r"\b(?:art|artwork|visual design|aesthetics|narrative|story|plot|backstory|lore|"
                   r"sound|audio|music design|technical|technology|architecture|implementation|"
                   r"engineering|roadmap|references|changelog|development|credits|marketing|"
                   r"build instructions|unit tests?|appendix|future work|glossary|style guide)\b"
                   r"|游戏风格|美术|视觉风格|界面风格|配色|音效|配乐|技术|工程|剧情|故事|叙事|世界观|背景设定|"
                   r"营销|竞品|附录|版本记录|更新记录|开发计划|参考资料|术语表", re.I)
TITLE = re.compile(r"^(.{1,55}?)[：:]\s*(.*)$")
SENTENCE = re.compile(r"[^.?!;。！？；\r\n]+")
WORD = re.compile(r"(?<![a-z0-9])[a-z]+(?![a-z0-9])|[\u3400-\u9fff]")
DISMISS = re.compile(r"\b(?:not planned|not implemented|out of scope|excluded|disabled|"
                     r"not supported|removed|unused|todo|tbd)\b|暂不|移除|未实现|不做|不采用|不涉及|未启用", re.I)
ASCII = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ*_","abcdefghijklmnopqrstuvwxyz  ")


def weight(title, parent=0):
    if CORE.search(title):
        return 4
    if OTHER.search(title):
        return -1
    if PLAY.search(title):
        return max(parent, 2)
    return parent


COSMETIC = re.compile(r"(?i)(?:美感|美术风格|装饰图案|色调|涂鸦|外观定制|角色外观|配色方案|"
                      r"\b(?:color palette|cosmetic only|illustration of|decorative icon|art style)\b)")


def lines(text):
    """Yield character start, end, context weight and heading flag."""
    stack, fence = [], None
    for line in re.finditer(r"[^\r\n]+", text):
        s = line[0].strip()
        if not s:
            continue
        if s.startswith(("\x60\x60\x60","~~~")):
            if not fence or fence == s[:3]:
                fence = None if fence else s[:3]
            yield line.start(), line.end(), -1, False
            continue
        if fence:
            yield line.start(), line.end(), -1, False
            continue
        clean = s[:256].strip("* \t")
        head = HEADING.match(s)
        numbered = NUMBERED.match(clean) if len(s) < 75 else None
        if head or (numbered and weight(numbered[1]) and not re.search("[.!?。！？]", s[-1:])):
            level = len(head[1]) if head else 2
            while stack and stack[-1][0] >= level:
                stack.pop()
            label = head[2] if head else numbered[1]
            grade = weight(label, stack[-1][1] if stack else 0)
            if level == 1 and re.search(r"game design document|游戏策划案|游戏设计文档",label,re.I):
                grade = 0
            if re.search(r"^(?:game |product )?overview\b|游戏概述|项目概述",label,re.I):
                grade = 2
            stack.append((level,grade))
            yield line.start(), line.end(), grade, True
            continue
        grade = stack[-1][1] if stack else 0
        label = TITLE.match(clean)
        if label:
            grade = weight(label[1], grade)
        if COSMETIC.search(clean) and grade < 4 and not PLAY.search(clean):
            grade = -1
        yield line.start(), line.end(), grade, False


def forms(word):
    yield word
    if not word.isascii():
        yield word[0]
        return
    first = word.split()[0]
    yield first
    for ending in ("s","es","ed","ing"):
        yield first+ending
    if first.endswith("e"):
        yield first+"d"
        yield first[:-1]+"ing"
    if first.endswith("y"):
        yield first[:-1]+"ies"
    if first in ("tap","hop","drop","hit","plan","stop","dig","flip"):
        yield first+first[-1]+"ing"
    if first == "throw":
        yield "thrown"


class Actions:
    def __init__(self, data):
        self.terms = defaultdict(dict)
        self.entries = []
        for key, groups in data["signals"].items():
            if data["items"][key]["role"] != "loop":
                continue
            for rule in groups + data["document_actions"].get(key, []):
                index = len(self.entries)
                self.entries.append((key,rule,(1<<len(rule))-1))
                for axis, synonyms in enumerate(rule):
                    for term in synonyms:
                        for unit in forms(term):
                            hits = self.terms[unit]
                            hits[index] = hits.get(index,0) | (1<<axis)

    def find(self, text, offset, source):
        candidates = {}
        for token in WORD.finditer(text):
            for key, bits in self.terms.get(token[0],{}).items():
                candidates[key] = candidates.get(key,0) | bits
        for index, bits in candidates.items():
            key, groups, expected = self.entries[index]
            if bits != expected:
                continue
            hit = evidence(text, groups, offset)
            if not hit:
                continue
            for e in hit:
                a = e["offset"]
                e.update(term=source[a:a+len(e["term"])], section="original")
            if key == "ball" and not re.search(r"\b(?:ball|puck|hoop|goal|basket|pitch|net)\w*|球",text):
                continue
            if key == "recall" and re.search(r"remember\w* (?:their|your|its) (?:old |past )?location",text):
                continue
            if key == "ranged" and re.search(r"\b(?:friendly|under|camp) fire\b",text) and not re.search(
                    r"\b(?:shoot|gun|rifle|ammo|reload|aim|pistol)\w*",text):
                continue
            yield key,hit


def windows(clean, start, end, expand):
    last = None
    for match in SENTENCE.finditer(clean, start, end):
        for p in range(match.start(), match.end(), 336):
            endpos = min(p+448,match.end())
            fragment = clean[p:endpos]
            if len(fragment.strip()) < 3 or DISMISS.search(fragment) or UNSET.search(fragment):
                continue
            normalized = fragment.translate(ASCII)
            yield p, normalized, None
            if (expand and last and endpos-last[0] <= 240 and LINK.search(normalized)
                    and re.fullmatch(r"[.!?。！？ ]+",clean[last[1]:p])):
                yield last[0], clean[last[0]:endpos].translate(ASCII), p
            last = (p,endpos)
            if endpos == match.end():
                break


def collect(index, text, masked, expand=True):
    working = list(masked)
    areas = []
    skipped = 0
    for start, end, grade, heading in lines(masked):
        if grade < 0:
            working[start:end] = " "*(end-start)
            skipped += end-start
        elif not heading:
            areas.append((start,end,grade))
    body = "".join(working)
    clean = affirmed(body)
    best, counts = {}, defaultdict(int)
    for a,b,grade in areas:
        seen = set()
        for p,frag,boundary in windows(clean,a,b,expand):
            for key,hit in index.find(frag,p,text):
                if key in seen:
                    continue
                if boundary:
                    offsets = [e["offset"] for e in hit]
                    if not min(offsets) < boundary <= max(offsets):
                        continue
                seen.add(key)
                counts[key] += 1
                score = 6 + grade + int(len(hit)>2) - int(bool(boundary))
                if key not in best or best[key]["weight"] < score:
                    best[key] = dict(start=p, end=p+len(frag), weight=score, linked=bool(boundary), evidence=hit)
    for key,item in best.items():
        item.update(lines=counts[key], score=item["weight"]+min(counts[key]-1,2))
    return body, best, dict(scanned=len(text), suppressed_chars=skipped)
