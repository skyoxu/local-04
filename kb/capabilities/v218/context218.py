"""Opt-in literal gameplay contexts. ADR-0040, ADR-0043, ADR-0044, ADR-0045."""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v217"))
from protected217 import Index, LIMIT, WINDOW, require, search as protected
from hybrid215 import terms, base

ARMS = ("baseline", "gate", "facets", "local")
BREAK = re.compile(r"[\r\n\v\f\x1c-\x1e\x85\u2028\u2029]")
HEADER = re.compile(r"^\s*(?:#{1,6}\s*|={2,}|<h[1-6]>|\u300a|\u3010)", re.I)
META = re.compile(
    r"^(?:game\s+)?(?:title|project|design document|game design document|gdd|authors?|status|document status|"
    r"version|revision|copyright|date|developer|genre|platform|audience|target audience|"
    r"team|changelog|last updated|table of contents|contents|release notes|licen[cs]e)\b"
    r"|^(?:last\s+(?:modified|edited)|updated|programming language|stack|authors?|document id)\b"
    r"|^(?:(?:\u72b6\u6001|\u5e73\u53f0)(?=[*\s_]*[:\uff1a])|\u9002\u7528\u7248\u672c|\u6280\u672f\u8def\u7ebf|\u6807\u9898|\u6e38\u620f\u540d|\u9879\u76ee\u540d|\u7248\u672c|\u6587\u6863|\u4fee\u6539\u8bb0\u5f55|\u66f4\u65b0\u65e5\u5fd7|\u5f00\u53d1\u8005|\u5f00\u53d1\u56e2\u961f|"
    r"\u4f5c\u8005|\u65e5\u671f|\u9002\u7528\u5e73\u53f0|\u76ee\u6807\u5e73\u53f0|\u6e38\u620f\u7c7b\u578b|\u76ee\u6807\u7528\u6237|\u53d7\u4f17|\u76ee\u5f55|\u7248\u6743|\u8bbe\u8ba1\u6587\u6863)"
    r"|^(?:v?\d+[./-])+\d+\b|(?:\u6e38\u620f\u8bbe\u8ba1\u6587\u6863|\u6e38\u620f\u7b56\u5212\u6848|game design document)\s*$", re.I)
TECH = re.compile(
    r"^(?:https?://|www\.|(?:pip|npm|git|dotnet)\s|[.]{1,2}[/\\]|[a-z]:\\)"
    r"|\b(?:install(?:ation)?|dependencies|package manager|readme|compiler|source code|"
    r"repository|system requirements|development environment|build (?:with|using|the)|"
    r"(?:unity|unreal|godot) engine|runtime requirements|operating system)\b"
    r"|(?:\u5b89\u88c5\u5411\u5bfc|\u5f00\u53d1\u5de5\u5177|\u5f00\u53d1\u73af\u5883|\u5f00\u53d1\u5f15\u64ce|\u6e38\u620f\u5f15\u64ce|\u6280\u672f\u6808|\u9879\u76ee\u7ed3\u6784|\u7f16\u8bd1|\u4f9d\u8d56\u5e93|\u5b89\u88c5\u8bf4\u660e|"
    r"\u786c\u4ef6\u914d\u7f6e|\u8fd0\u884c\u73af\u5883|\u6e90\u4ee3\u7801|\u7f16\u8bd1\u5668|\u6784\u5efa\u6b65\u9aa4|\u8fd0\u884c\u65f6\u4f9d\u8d56|\u9879\u76ee\u76ee\u5f55|\u4ee3\u7801\u4ed3\u5e93|\u90e8\u7f72\u6b65\u9aa4)|\.(?:exe|cs|js|ts|cpp|gd|md)\b", re.I)
GAME = re.compile(
    r"\b(?:players?|enemies|enemy|avatars?|characters?|allies|opponents?|units?|heroes|"
    r"gain|earn|lose|move|press|collect|spend|unlock|defend|cast|attack|dodge|build|"
    r"jump|shoot|choose|win|score|turn|damage|health|cost|cooldown|draw|roll|equip|"
    r"restore|trigger|respawn|upgrade|capture|destroy|craft|trade|consume|reward|buy|"
    r"sell|spawn|place|drag|click|pick|rotate|drop|escape|select|enter|exit|recover)s?\b"
    r"|\u73a9\u5bb6|\u654c\u4eba|\u89d2\u8272|\u5355\u4f4d|\u4e3b\u89d2|\u961f\u53cb|\u884c\u52a8|\u79fb\u52a8|\u653b\u51fb|\u51fb\u8d25|\u4f24\u5bb3|\u8df3\u8dc3|\u6d88\u8017|\u83b7\u5f97|"
    r"\u6062\u590d|\u62a4\u76fe|\u751f\u547d|\u89e6\u53d1|\u56de\u5408|\u5956\u52b1|\u6309\u4e0b|\u9009\u62e9|\u89e3\u9501|\u5347\u7ea7|\u8fdb\u5165|\u8d62\u5f97|\u7ed3\u675f|\u5efa\u9020|"
    r"\u6536\u96c6|\u653e\u7f6e|\u8eb2\u907f|\u70b9\u51fb|\u4f7f\u7528|\u91cd\u751f|\u53d1\u5c04|\u91ca\u653e|\u8d2d\u4e70|\u51fa\u552e|\u5408\u6210|\u964d\u4f4e|\u589e\u52a0|\u6263\u9664", re.I)
BLOCK = re.compile(
    r"\b(?:not|never|no|cannot|apart from|other than|excluding|immune|unaffected|excepting|without|unless|except|neither|nor|unable|unable to|lack(?:s|ing)?|fail(?:s|ed)? to|disallow\w*|instead|rather than|"
    r"only if|otherwise|prohibited|forbidden|prevent\w*|avoid\w*|disable\w*)\b|n['\u2019]t\b"
    r"|\u2260|\u7121|\u4e26\u975e|\u9664.{1,128}?\u5916|\u4ee5\u5916|\u4e4b\u5916|[\u6c92\u4e0d\u672a\u65e0\u975e\u7981\u52ff\u83ab\u522b\u6ca1\u4ec5]|\u9664\u5916|\u9664\u975e|\u5426\u5219|\u907f\u514d|\u65e0\u6cd5|\u800c\u975e|\u53ea\u8981|\u53ea\u6709|\u4f8b\u5916|!=", re.I)
HARD = re.compile(r"[;\uff1b\u3002\uff01\uff1f!?|\uff5c\u2192\u21d2\u2022]|->|=>|\.(?=\s|$)")
PARTS = re.compile(
    r"(?<=\u540e)(?=\u82e5|\u5f53(?!\u524d)|\u5982\u679c)|(?<=\s)(?=(?:while|whereas|when|but|until|if|unless)\b)|(?<!\d)[,:]|[,:](?!\d)|[\uff0c\u3001\uff1a]|\b(?:and then|and|then|also|which|so that|thereby|to (?=gain|earn|"
    r"restore|increase|unlock|reduce|recover))\b|\u968f\u540e|\u7136\u540e|\u63a5\u7740|\u800c(?=\u654c\u4eba|\u73a9\u5bb6|\u961f\u53cb)|\u540c\u65f6|\u5e76\u4e14|(?<![\u5408\u517c\u5f52\u541e])\u5e76(?=[\u83b7\u6062\u56de\u4f7f\u589e\u51cf\u6263\u9020\u89e6\u6d88\u6276\u91ca\u89e3\u964d\u653b\u6389])|\u4ece\u800c|"
    r"(?=\u4f7f\u5f97|\u5bfc\u81f4)|(?<=\u65f6)(?=\u73a9\u5bb6|\u89d2\u8272|\u654c\u4eba|\u83b7\u5f97|\u6d88\u8017|\u89e6\u53d1)", re.I)
CONDITION = re.compile(
    r"^(?:if|when(?:ever)?|while|after|before|upon|once|during|every|until|on)\b"
    r"|^(?:\u5f53|\u82e5|\u5982\u679c|\u6bcf|\u5728|\u4e00\u65e6)|(?:\u65f6|\u540e|\u524d)$", re.I)
EFFECT = re.compile(
    r"\b(?:gain|earn|receive|restore|recover|grant|trigger|unlock|reduce|increase|"
    r"lose|cause|become|result|deal|heal|apply|add|reset|stun|remove|drop|spawn)"
    r"(?:s|ed|ing)?\b|\u83b7\u5f97|\u6062\u590d|\u53d7\u5230|\u51cf\u5c11|\u5931\u53bb|\u89e6\u53d1|\u5bfc\u81f4|\u4f7f\u5f97|\u589e\u52a0|\u89e3\u9501|\u9020\u6210|"
    r"\u63d0\u5347|\u964d\u4f4e|\u751f\u6210|\u53d8\u6210|\u6389\u843d|\u6263\u9664|\u5956\u52b1|\u7729\u6655|\u6e05\u9664", re.I)
TRIM = " \t"


def exclusion(q):
    text = q.strip(" \t*-_[]()\uff08\uff09#>~`")
    # Inline references describe provenance. Do not infer a technical
    # instruction from the extension of a source citation within prose.
    technical = re.sub(r"\x60[\w./\\-]+\.(?:cs|js|ts|cpp|gd|md)(?::\d+(?:-\d+)?)?\x60",
                       "", q, flags=re.I).strip()
    if not re.search(r"[A-Za-z\u3400-\u9fff]", technical):
        technical = text
    category = ("metadata" if META.search(text) else "technical" if TECH.search(technical)
                else "heading" if HEADER.match(q) else "")
    if not category:
        return ""
    if re.match(r"^build (?:with|using|the)\b", text, re.I):
        text = text[5:]
    if category == "technical":
        # Generic dialog navigation in setup instructions is not gameplay.
        text = re.sub(r"\b(?:click|select|press|enter|exit|choose)\b|"
                      r"\u70b9\u51fb|\u9009\u62e9|\u6309\u4e0b|\u8fdb\u5165", " ", text, flags=re.I)
    signals = list(GAME.finditer(text))
    if re.search(r"(?:\b(?:hp|xp|mp|health|stamina|score)\b|\u751f\u547d|\u4f53\u529b)\s*[<>=\u2264\u2265]", text, re.I):
        return ""
    if category == "heading" and re.fullmatch(
            r"(?:player|enemy|character|unit)\s+(?:health|score|damage|turn|cooldown)", text, re.I):
        return category
    if len(signals) >= 2 or (signals and re.search(r"\d", text) and EFFECT.search(text)):
        return ""
    return category


def partition(q, left, right, delimiter):
    for m in delimiter.finditer(q, left, right):
        yield left, m.start()
        left = m.end()
    yield left, right


def clip(q, a, b):
    while a < b and q[a] in TRIM:
        a += 1
    while a < b and q[b-1] in TRIM:
        b -= 1
    return a, b


def fragments(q, lang, local):
    # Never join words, adjacent subjects or lines. Narrowing a negation or
    # exception can invert its sense, so the entire query remains atomic.
    if BLOCK.search(q):
        return
    seen = {q.strip(TRIM + ".\u3002")}
    facets, clauses = [], []
    for a, b in partition(q, 0, len(q), HARD):
        a, b = clip(q, a, b)
        if exclusion(q[a:b]):
            continue
        # Drop a leading labeled field as a unit, before its colon can
        # leave an unrelated value eligible for its own query.
        boundary = re.search(r"[,\uff0c]", q[a:b])
        if boundary:
            first = q[a:a+boundary.start()]
            if re.search(r"[:\uff1a]", first) and exclusion(first) in ("metadata", "technical"):
                a, b = clip(q, a+boundary.end(), b)
        pieces = [clip(q, x, y) for x, y in partition(q, a, b, PARTS)]
        pieces = [(x, y) for x, y in pieces if y > x]
        split = len(pieces) > 1
        for x, y in pieces:
            text = q[x:y]
            if (text in seen or exclusion(text) or bool(base.HAN.search(text)) != (lang == "zh")
                    or not re.search(r"[a-zA-Z\u3400-\u9fff]", text)):
                continue
            plain = re.sub(r"^(?:[-*+>]\s+|\d+[.)]\s+|[*_]+)+", "", text)
            if split and (CONDITION.search(plain) or EFFECT.search(text) or GAME.search(text)):
                kind = ("condition" if CONDITION.search(plain) else
                        "effect" if EFFECT.search(text) else "action")
                facets.append((kind, x, y))
                seen.add(text)
            elif local:
                clauses.append(("clause", x, y))
                seen.add(text)
    # A separate budget for independent clauses prevents a long list from
    # starving the condition or the consequences. Never widen a piece.
    yield from facets[:4]
    yield from clauses[:4]


def validate_text(q, lang):
    terms(q, lang)
    require(not BREAK.search(q), "single line required")
    require(not re.search(r"[\u0400-\u052f\u3041-\u3096\u30a1-\u30fa\uac00-\ud7af]", q),
            "unsupported script in query")
    if lang == "en":
        require(re.search("[a-zA-Z]", q), "English text required")


def plan(q, lang, arm):
    require(arm in ARMS, "invalid strategy")
    validate_text(q, lang)
    if arm != "baseline" and (reason := exclusion(q)):
        return reason, []
    spans = [("original", 0, len(q))]
    if arm in ("facets", "local"):
        spans.extend(fragments(q, lang, arm == "local"))
    return "", spans


def merge(routes):
    if not routes:
        return []
    raw = routes[0]
    order = raw["final"]
    extra = []
    # At most one new top-ten candidate per clause, four overall.
    for part in routes[1:]:
        for doc in part["final"][:3]:
            if doc not in order[:WINDOW] and doc not in extra:
                extra.append(doc)
                break
        if len(extra) == 4:
            break
    if not extra:
        return order[:]
    keep = set(raw["dense"][:5] + raw["lexical"][:3])
    head = [doc for doc in order[:WINDOW] if doc in keep]
    for doc in order[:WINDOW]:
        if len(head) >= WINDOW - min(2, len(extra)):
            break
        if doc not in head:
            head.append(doc)
    head.sort(key=order.index)
    # Retain original dense top 21 and lexical top 5 at the outer cut.
    required = set(raw["dense"][:21] + raw["lexical"][:5])
    tail = [doc for doc in order if doc not in head and doc not in extra]
    excess = len(set(extra).difference(order))
    for doc in reversed(tail[:]):
        if excess and doc not in required:
            tail.remove(doc)
            excess -= 1
    # If original head guards consumed optional slots, undo novel promotions first.
    for doc in reversed(extra[:]):
        if excess and doc not in order:
            extra.remove(doc)
            excess -= 1
    result = head + extra + tail
    require(len(set(result)) == len(result) == LIMIT, "invalid merge")
    return result


def search(index, query, arm="local"):
    reason, spans = plan(query, index.lang, arm)
    routes = []
    for kind, start, end in spans:
        result = protected(index, query[start:end])
        routes.append(dict(kind=kind, start=start, end=end, dense=result["dense"],
                           lexical=result["lexical"], similarities=result["similarities"],
                           final=result["final"]))
    final = merge(routes)
    return dict(arm=arm, lang=index.lang, mode=index.view["mode"], snapshot=index.view["snapshot_id"],
                catalog_version=index.view["catalog_version"], reason=reason, routes=routes,
                final=final, picks=final[:WINDOW], refs=[index.refs[key] for key in final])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("author", "evaluation"))
    cli.add_argument("lang", choices=("zh", "en"))
    cli.add_argument("model", type=Path)
    cli.add_argument("query")
    cli.add_argument("--arm", choices=ARMS, default="local")
    args = cli.parse_args()
    index = Index(args.mode, args.lang, args.model, True)
    print(json.dumps(search(index, args.query, args.arm), ensure_ascii=False, allow_nan=False))
