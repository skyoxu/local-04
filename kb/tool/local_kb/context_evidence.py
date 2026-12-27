"""Recover an operation only from an affirmative, local behavior description. ADR-0061."""
import re

if __package__:
    from .concept_index import UNSET
    from .document_passages import ASCII, DISMISS, SENTENCE, lines
    from .semantic import NEG, evidence
else:
    from concept_index import UNSET
    from document_passages import ASCII, DISMISS, SENTENCE, lines
    from semantic import NEG, evidence


IDENTIFIER = re.compile(r"(?P<q>`{1,2})\s*([\w]{1,48})(?:\s*(==|=|is)\s*(true|1))?\s*(?P=q)",re.I)
NONPLAY = re.compile(
    r"(?i)\b(?:print|debug|log|console|trace|telemetry|schema|example|rename|"
    r"reserved|placeholder|unused|deprecated|never|false|impossible|ignore|forbid|"
    r"reject|out of scope|disabled|planned|not yet|future work|either|hypothetical)\b"
    r"|打印|调试|日志|埋点|字段名|示例|文档路径|否决|忽略|仅供参考|未实现|暂缓|规划中|"
    r"不允许|禁用|不生效|未启用|并非|尚未|不执行|未落地")
THREAT = re.compile(r"(?i)\b(?:dodger|dashing player|evading player)\b|闪避者|躲避者|闪避的玩家")
WINDOW = 192


def scrub(text, spans):
    # Every mask stays in force. Recognize only isolated, simple inline identifiers.
    clean = list(text)
    markers = []
    for span in spans:
        start,end = span["start"],span["end"]
        clean[start:end] = " "*(end-start)
        if span["reason"]!="technical" or end-start>80:
            continue
        m = IDENTIFIER.fullmatch(text[start:end])
        adjacent = text[max(0,start-1):start] in ("/","\\",".") or text[end:end+1] in ("/","\\")
        if m and not adjacent and not re.match(r"\.\w",text[end:end+2]):
            markers.append(dict(name=m[2].casefold(),test=bool(m[3]),start=start,end=end))
    return "".join(clean),markers


def clauses(source,markers):
    """Join only inside a sentence on one physical line. No code fences or suppressed headings."""
    cursor = 0
    for start,end,grade,heading in lines(source):
        if heading or grade<0:
            continue
        for phrase in SENTENCE.finditer(source,start,end):
            a,b = phrase.span()
            while cursor<len(markers) and markers[cursor]["start"]<a:
                cursor += 1
            inside = []
            while cursor<len(markers) and markers[cursor]["start"]<b:
                if markers[cursor]["end"]<=b:
                    inside.append(markers[cursor])
                cursor += 1
            if not inside and not THREAT.search(phrase[0]):
                continue
            if b-a>448:
                continue
            plain = phrase[0].translate(ASCII)
            if any(rx.search(plain) for rx in (DISMISS,UNSET,NEG,NONPLAY)):
                continue
            yield a,b,plain,inside


def support(text,rule,clause):
    a,b,plain,inside = clause
    names,tests = rule["commands"],rule["conditions"]
    commands = [p for p in inside if not p["test"] and p["name"] in names]
    if names and not commands:
        return None
    words = evidence(plain,rule["groups"],a)
    if not words:
        return None
    start = min(e["offset"] for e in words)
    end = max(e["offset"]+len(e["term"]) for e in words)
    markers = []
    if commands:
        cmd = min(commands,key=lambda p:abs(start-p["start"]))
        markers.append(dict(cmd,role="command"))
        if tests:
            predicate = next((p for p in inside if p["name"] in tests and p["start"]>=end),None)
            if not predicate or cmd["end"]>start:
                return None
            markers.append(dict(predicate,role="condition"))
    if markers and max(end,markers[-1]["end"])-min(start,markers[0]["start"])>WINDOW:
        return None
    for e in words:
        pos = e["offset"]
        e.update(term=text[pos:pos+len(e["term"])],section="original")
    return dict(start=a,end=b,evidence=words,identifiers=markers,
                mode="command" if markers else "behavior")


def scan(data,text,spans):
    source,markers = scrub(text,spans)
    matches = {}
    for clause in clauses(source,markers):
        for rule in data["context_rules"]:
            key = rule["key"]
            if key not in matches:
                match = support(text,rule,clause)
                if match:
                    matches[key] = match
    if matches:
        # A variant in an ignored section cannot bind the recovered operation.
        body = list(source)
        for start,end,grade,_ in lines(source):
            if grade<0:
                body[start:end] = " "*(end-start)
        source = "".join(body)
    return source,matches
