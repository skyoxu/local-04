"""Deterministic, literal gameplay features for the full-file scan. ADR-0043/0044."""
import re
from decimal import Decimal
from unicodedata import normalize

# Categories are evidence, not labels. A text may contain several bindings.
KINDS = {
    "actor": {
        "player": r"\bplayers?\b|\u73a9\u5bb6|\u4e3b\u89d2", "enemy": r"\b(?:enem(?:y|ies)|monsters?)\b|\u654c\u4eba|\u602a\u7269|\u654c\u65b9",
        "ally": r"\ball(?:y|ies)\b|\u53cb\u519b|\u961f\u53cb", "system": r"\bsystem\b|\u7cfb\u7edf",
    },
    "object": {
        "health": r"\b(?:health|hp|life)\b|\u751f\u547d|\u8840\u91cf|\u4f53\u529b\u503c",
        "energy": r"\b(?:energy|mana|stamina)\b|\u80fd\u91cf|\u6cd5\u529b|\u8010\u529b",
        "shield": r"\b(?:shield|barrier)s?\b|\u62a4\u76fe|\u5c4f\u969c",
        "damage": r"\bdamage\b|\u4f24\u5bb3", "resource": r"\b(?:gold|coins?|currency)\b|\u91d1\u5e01|\u8d27\u5e01",
        "speed": r"\bspeed\b|\u901f\u5ea6", "item": r"\bitems?\b|\u7269\u54c1|\u9053\u5177",
        "card": r"\bcards?\b|\u5361\u724c|\u624b\u724c", "score": r"\b(?:score|points?)\b|\u5206\u6570|\u5f97\u5206",
        "time": r"\b(?:timer|duration|cooldown)s?\b|\u8ba1\u65f6|\u6301\u7eed\u65f6\u95f4|\u51b7\u5374",
    },
    "effect": {
        "gain": r"\b(?:gain|restore|add|increase|recover|heal|regenerate)s?\b|\u6062\u590d|\u589e\u52a0|\u83b7\u5f97|\u6cbb\u7597|\u63d0\u5347",
        "loss": r"\b(?:lose|spend|drain|remove|consume|reduce|decrease|deplete)s?\b|\u5931\u53bb|\u6d88\u8017|\u964d\u4f4e|\u51cf\u5c11|\u6263\u9664",
        "open": r"\b(?:open|unlock|enable|activate)s?\b|\u89e3\u9501|\u5f00\u542f|\u6fc0\u6d3b|\u6253\u5f00",
        "close": r"\b(?:close|lock|disable|expire)s?\b|\u9501\u5b9a|\u5173\u95ed|\u7981\u7528|\u5931\u6548",
        "stop": r"\b(?:stun|block|interrupt|cancel|prevent)s?\b|\u6253\u65ad|\u53d6\u6d88|\u51fb\u6655|\u963b\u6b62|\u683c\u6321",
    },
    "action": {
        "move": r"\b(?:move|walk|run|travel)s?\b|\u79fb\u52a8|\u5954\u8dd1|\u884c\u8d70",
        "jump": r"\bjump(?:s|ing)?\b|\u8df3\u8dc3|\u8d77\u8df3", "attack": r"\b(?:attack|strike|hit|shoot)s?\b|\u653b\u51fb|\u6253\u51fb|\u5c04\u51fb|\u547d\u4e2d",
        "draw": r"\bdraws?\b|\u62bd\u724c", "discard": r"\bdiscards?\b|\u5f03\u724c",
        "take": r"\b(?:collect|pick up|pickup|gather)s?\b|\u62fe\u53d6|\u6536\u96c6",
        "use": r"\b(?:use|play|cast)s?\b|\u4f7f\u7528|\u65bd\u653e|\u6253\u51fa",
        "die": r"\b(?:dies?|death|killed|defeated)\b|\u6b7b\u4ea1|\u51fb\u8d25",
    },
    "scope": {
        "single": r"\b(?:one|single) (?:enemy|target)\b|\u5355\u4f53|\u5355\u4e2a\u76ee\u6807",
        "all": r"\ball (?:enemies|targets)\b|\u5168\u4f53\u76ee\u6807|\u6240\u6709\u654c\u4eba|\u5168\u4f53\u654c\u4eba",
        "local": r"\b(?:nearby|adjacent)\b|\u9644\u8fd1|\u76f8\u90bb",
        "global": r"\bglobally\b|\u5168\u5c40",
    },
    "trigger": {
        "if": r"\b(?:if|once|whenever|when|upon|after|before|while|until|unless)\b|\u5982\u679c|\u5f53|\u6bcf\u5f53|\u4e4b\u540e|\u4e4b\u524d|\u671f\u95f4|\u9664\u975e|\u76f4\u5230",
        "repeat": r"\b(?:every|per|each|repeatedly)\b|\u6bcf|\u5468\u671f|\u95f4\u9694",
    },
    "negative": {
        "no": r"\b(?:not|never|without|no|cannot|unless)\b|n['\u2019]t\b|\u4e0d\u80fd|\u4e0d\u4f1a|\u4e0d(?!\u65ad|\u505c|\u65f6|\u4e45|\u540c|\u5c11|\u8db3|\u4ec5|\u4f46)|\u65e0\u6cd5|\u7981\u6b62|\u672a(?!\u6765)|\u9664\u975e|\u65e0\u6548",
    },
}
PATTERNS = [(kind, key, re.compile(expr, re.I)) for kind, terms in KINDS.items()
            for key, expr in terms.items()]
OPS = {
    "!=": r"!=|\u2260",
    ">=": r">=|\u2265|at least|no less than|\u4e0d\u5c11\u4e8e|\u4e0d\u4f4e\u4e8e|\u5927\u4e8e\u7b49\u4e8e|\u81f3\u5c11",
    "<=": r"<=|\u2264|at most|no more than|\u4e0d\u8d85\u8fc7|\u4e0d\u9ad8\u4e8e|\u5c0f\u4e8e\u7b49\u4e8e|\u81f3\u591a",
    ">": r">|above|over|greater than|more than|\u9ad8\u4e8e|\u5927\u4e8e|\u8d85\u8fc7",
    "<": r"<|below|under|less than|lower than|\u4f4e\u4e8e|\u5c0f\u4e8e|\u5c11\u4e8e",
    "=": r"==|=|exactly|\u7b49\u4e8e",
}
COMPARE = re.compile(
    "|".join("(?P<c%d>%s)" % (i, exp) for i, exp in enumerate(OPS.values())), re.I)
VALUE = re.compile(r"\s*([+-]?\d+(?:\.\d+)?)(?:\s*(%|\uff05))?(?!\d|\.\d)")
TOKEN = re.compile(r"[a-z]+(?:['\u2019][a-z]+)?|[\u3400-\u9fff]|[+-]?\d+(?:\.\d+)?|!=|[<>=]=?|[%\u2265\u2264\u2260]", re.I)


def atoms(text):
    """Return local offsets. Never construct a query from the normalized evidence."""
    hits = []
    for m in COMPARE.finditer(text):
        value = VALUE.match(text, m.end())
        if not value or (m[0][0].isascii() and m[0][0].isalpha() and m.start()
                         and text[m.start()-1].isalpha()):
            continue
        op = list(OPS)[int(m.lastgroup[1:])]
        hits.append(dict(role="condition", value=op + format(Decimal(value[1]), "f") + ("%" if value[2] else ""),
                         start=m.start(), end=value.end()))
    guards = [(h["start"], h["end"]) for h in hits]
    for role, label, pattern in PATTERNS:
        for m in pattern.finditer(text):
            if role == "negative" and any(a <= m.start() < b for a, b in guards):
                continue
            hits.append(dict(role=role, value=label, start=m.start(), end=m.end()))
    return sorted(hits, key=lambda h: (h["start"], h["end"], h["role"]))


def features(hits):
    return {h["role"] + "/" + h["value"] for h in hits}


def tokens(text):
    return tuple(TOKEN.findall(normalize("NFKC", text).casefold()))


def shingles(seq):
    return set(zip(seq, seq[1:])) if len(seq) > 1 else set(seq)


def overlap(a, b):
    return len(a & b) / max(1, len(a | b))
