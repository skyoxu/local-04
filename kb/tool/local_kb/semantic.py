"""Evidence-constrained action retrieval. ADR-0056."""
from functools import lru_cache
import re

if __package__:
    from .pairing import infer as previous
    from .screening import sections
else:
    from pairing import infer as previous
    from screening import sections

NEG = re.compile(r"\b(?:no|not|never|without|cannot|can't|doesn't|avoid using|disabled|exclude)\b"
                 r"|不含|不使用|禁止|没有|不支持|不需要|无需|不用|排除|不能|不会|不得|无法|不可")
CUT = re.compile(r"[.!?;\n。！？；]|\b(?:but|instead)\b|但是|而是|但可")
WINDOW = 112


def word(term):
    if not term.isascii():
        return re.escape(term)
    forms = {term, term+"s", term+"es", term+"ing", term+"ed"}
    if term.endswith("e"):
        forms.update((term+"d", term[:-1]+"ing"))
    if term.endswith("y"):
        forms.add(term[:-1]+"ies")
    if term in ("tap", "hop", "drop", "hit", "plan", "stop", "dig", "flip"):
        forms.add(term+term[-1]+"ing")
    if term == "throw":
        forms.add("thrown")
    return r"(?<![a-z0-9])(?:" + "|".join(re.escape(t) for t in sorted(forms)) + r")(?![a-z0-9])"


@lru_cache(maxsize=768)
def pattern(group):
    return re.compile("|".join(word(t) for t in group))


def evidence(line, groups, offset):
    hits = []
    for group in groups:
        found = list(pattern(tuple(group)).finditer(line))
        if not found:
            return None
        hits.append(found)
    for start in sorted({m.start() for options in hits for m in options}):
        chosen = [next((m for m in options if start <= m.start() and
                        m.end() <= start + WINDOW), None) for options in hits]
        if not all(chosen):
            continue
        ordered = sorted(chosen, key=lambda m: m.start())
        if any(x.end() > y.start() for x, y in zip(ordered, ordered[1:])):
            continue
        if NEG.search(line[max(0, start-55):ordered[-1].end()]):
            continue
        return [dict(offset=offset+m.start(), term=m.group()) for m in chosen]
    return None


def recognize(data, text):
    cleaned = re.sub(r"(?m)^# [^\n]*$", "", text[:6000])
    if len(text) > 1600:
        cleaned = sections(cleaned)
    intro = re.sub(r"[ \t\r*-]+", " ", cleaned.casefold())[:2400]
    matches = {}
    start = 0
    for boundary in [*CUT.finditer(intro), None]:
        line = intro[start:boundary.start() if boundary else len(intro)]
        if len(line.strip()) >= 3:
            for name, rules in data["signals"].items():
                if name in matches:
                    continue
                for rule in rules:
                    hit = evidence(line, rule, start)
                    if hit:
                        matches[name] = hit
                        break
        if boundary:
            start = boundary.end()
    return matches


def enrich(data, hits):
    rules = data["rules"]
    terms, genres = dict(rules["terms"]), dict(rules["genres"])
    for key, clues in hits.items():
        item = terms[key]
        # A term is enabled only after every independent group matched the same clause.
        added = [re.escape(c["term"]) + (r"(?![a-z0-9])" if c["term"].isascii() else "")
                 for c in clues]
        terms[key] = dict(item, terms=list(dict.fromkeys(item["terms"] + added)))
        if data["items"][key]["role"] != "loop":
            continue
        for guide in data["associations"].get(key, []):
            genres[guide] = genres.get(guide, []) + added[:1]
    return dict(data, rules=dict(rules, terms=terms, genres=genres))


def affirmed(text):
    """Mask explicit negative spans without moving the other evidence."""
    chunks = re.split(r"([,\uff0c;\uff1b.!?\u3002\uff01\uff1f\n]|\bbut\b|\binstead\b|\u4f46\u662f|\u800c\u662f|\u4f46\u53ef)", text, flags=re.I)
    for idx in range(0, len(chunks), 2):
        part = chunks[idx]
        match = NEG.search(part.lower())
        if match:
            chunks[idx] = part[:match.start()] + " " * (len(part)-match.start())
    return "".join(chunks)


def infer(data, text):
    if "signals" not in data:
        return previous(data, text)
    if len(text) <= 1600:
        text = affirmed(text)
    baseline = previous(data, text)
    if len(text) > 1600 and baseline["loops"]:
        out, hits, mode = baseline, {}, "established"
    else:
        hits = recognize(data, text)
        out = previous(enrich(data, hits), text) if hits else baseline
        mode = "compact" if len(text) <= 1600 else "fallback"
    out["retrieval"] = dict(mode=mode, signals=hits, window=WINDOW,
                            needs_clarification=not out["loops"] or bool(out["gaps"]),
                            questions=[] if out["loops"] else ["player_action", "target_or_constraint",
                                                                "result_or_end_condition"])
    return out
