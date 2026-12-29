"""Bounded offline ranking experiments. ADR-0040, ADR-0043, ADR-0044, ADR-0065."""
from collections import defaultdict
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v220"))
import whole220 as base
from budget219 import require, rerank

HEADER = re.compile(r"^(?:#{1,6}(?:\s+|(?=[\u3400-\u9fff]))|<h[1-6]>|\u3010[^\u3011]+\u3011$)", re.I)
CHANGE = re.compile(
    r"\b(?:open|close|break|explode|expire|recharge|drain|disappear|return|reset|reveal|"
    r"convert|swap|combine|block|reflect|bounce|slide|push|pull|fall|split|double|stack|"
    r"reduce|replace|remove|grant|restore|regenerate|increase|decrease|switch|activate|"
    r"deplete|refresh|transfer|cancel|interrupt|stun|prevent|slow|accelerate)s?\b"
    r"|\u6253\u5f00|\u5173\u95ed|\u7206\u70b8|\u5230\u671f|\u6d88\u5931|\u91cd\u7f6e|\u663e\u793a|\u6fc0\u6d3b|\u8f6c\u5316|\u53cd\u5f39|\u5206\u88c2|\u53e0\u52a0|\u6253\u65ad|\u8f6c\u79fb|\u5207\u6362|\u52a0\u901f|\u51cf\u901f|\u53d6\u6d88|\u53d8\u4e3a|\u51cf\u5c11|\u79fb\u9664|\u586b\u5145|\u8fd4\u56de|\u6467\u6bc1",
    re.I)
PARAM = re.compile(
    r"\b(?:range|radius|speed|duration|delay|capacity|limit|interval|chance|amount|"
    r"cooldown|rate|charges|distance)\b|\u534a\u5f84|\u6301\u7eed|\u51b7\u5374|\u6982\u7387|\u95f4\u9694|\u4e0a\u9650|\u901f\u5ea6|\u8303\u56f4", re.I)
INLINE = re.compile(r"(\x60+)([^\x60]*?)\1")
WORDS = re.compile(r"[a-zA-Z]+|[\u3400-\u9fff]|\d+")


TAG = re.compile(r"^\u3010[^\u3011]+\u3011\s*(\S.*)$")
RETURN = re.compile(r"^return\b(?:.*;\s*|(?:\s+(?:false|true|null|none|-?[\d.]+))?)$", re.I)


def tagged_body(q, lang):
    """Only a heading refusal can be reconsidered. Never bypass a technical veto."""
    match = TAG.match(q)
    if not match or len(q) > 420:
        return ""
    try:
        if base.plan(q, lang, "local")[0] != "heading" or base.plan(match[1], lang, "local")[0]:
            return ""
    except ValueError:
        return ""
    return match[1]


def weight(q, lang, reason):
    tagged = tagged_body(q, lang) if reason == "excluded" else ""
    if not tagged and reason not in ("selected", "budget", "weak", "technical"):
        return 0
    if len(q) > 420 or RETURN.fullmatch(tagged or q):
        return 0
    visible = INLINE.sub(" ", tagged or q)
    prose = base.CODE.sub(" ", visible)
    change = CHANGE.search(prose)
    action = change and WORDS.search(prose[:change.start()] + " " + prose[change.end():])
    numeric = PARAM.search(prose) and re.search(r"\d", prose) and re.search(r"[|:=\uff1a]", prose)
    masked = visible != q and not any(p.search(prose) for p in (base.GAME, base.EFFECT, base.CONDITION))
    if tagged or reason in ("weak", "technical") or masked:
        if not (action or numeric or (tagged and base.GAME.search(prose))):
            return 0
        # Technical lines returned early from classify. Reapply language and
        # context validation on the unmodified input before granting a slot.
        if lang == "zh" and len(re.findall("[A-Za-z]+", q)) > len(base.base.HAN.findall(q)):
            return 0
        try:
            if not tagged and base.plan(q, lang, "local")[0]:
                return 0
        except ValueError:
            return 0
    signals = {m[0].casefold() for m in base.GAME.finditer(prose)}
    consequence = bool(base.EFFECT.search(prose) or action or numeric)
    return 1 + min(3, len(signals)) + 2 * consequence + int(bool(base.CONDITION.search(prose)))


def sections(text, lang):
    """Use visible section boundaries, then round-robin strong distinct lines."""
    _, reasons = base.pick(text, lang)
    chapter, offset, comment = 0, 0, False
    groups = defaultdict(list)
    seen = set()
    for n, raw in enumerate(text.splitlines(keepends=True)):
        q = raw.strip()
        start = offset + len(raw) - len(raw.lstrip())
        offset += len(raw)
        if reasons[n] == "code":
            continue
        if comment or "<!--" in q:
            cursor = 0
            while (pos := q.find("-->" if comment else "<!--", cursor)) >= 0:
                cursor = pos + (3 if comment else 4)
                comment = not comment
            continue
        if HEADER.match(q):
            reasons[n] = "markup"
            chapter += 1
            continue
        score = weight(q, lang, reasons[n])
        if not score:
            if reasons[n] in ("selected", "budget"):
                reasons[n] = "technical"
            continue
        if q in seen:
            reasons[n] = "duplicate"
            continue
        seen.add(q)
        reasons[n] = "budget"
        groups[chapter].append(dict(line=n+1, start=start, end=start+len(q), weight=score,
                                    chapter=chapter))
    slots = []
    for rows in groups.values():
        for depth, row in enumerate(sorted(rows, key=lambda r: -r["weight"])):
            slots.append((depth, -row["weight"], row["line"], row))
    choices = [item[-1] for item in sorted(slots)[:base.LINES]]
    for row in choices:
        reasons[row["line"]-1] = "selected"
    return sorted(choices, key=lambda r: r["line"]), reasons


def reserve(pool, raw):
    """Keep the old head and include up to ten lexical and fifteen dense leaders."""
    require(len(pool) == len(set(pool)) == 30, "invalid pool")
    priority = [*pool[:10], *raw["dense"][:15], *raw["lexical"][:10]]
    keep = set(priority)
    require(len(keep) <= 30, "incompatible head")
    for key in pool:
        if len(keep) == 30:
            break
        keep.add(key)
    return [key for key in dict.fromkeys(pool + priority) if key in keep]


def order(row, arm, quota):
    require(arm in ("selective", "adaptive"), "unknown arm")
    routes, pool = row["routes"], row["pool"]
    if quota and routes:
        pool = reserve(pool, routes[0])
    return rerank(routes, pool) if arm == "adaptive" else pool


def grounded(passages):
    """Prefer one high local rank with independent retrieval agreement."""
    votes = defaultdict(dict)
    for part in passages:
        raw = part["routes"][0]
        agreement = set(raw["dense"][:5]).intersection(raw["lexical"][:5])
        for rank, key in enumerate(part["final"], 1):
            strength = (1 + 0.5 * (key in agreement)) / (3 + rank)
            votes[key].setdefault(part["literal"], (strength, part["line"]))
    result = []
    for key, evidence in votes.items():
        best = sorted(evidence.values(), key=lambda x: (-x[0], x[1]))[:3]
        score = sum(w * point for w, (point, _) in zip((1, .20, .10), best))
        result.append(dict(id=key, score=score, lines=[n for _, n in best]))
    return sorted(result, key=lambda r: -r["score"])[:30]
