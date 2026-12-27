"""Sparse bilingual concept vectors for offline retrieval. ADR-0057."""
from collections import Counter, defaultdict
from math import fsum, log, sqrt
import re

if __package__:
    from .semantic import affirmed
else:
    from semantic import affirmed

STOP = frozenset("""the and with while once after this that for above over under before near only
against any than another from into then being also must about between either upon again they how
each without around across several limited next during using when until one match player players
game gameplay goal same every through action level current another point time character control
world area first win new clear make get their are can still return gives different where then
move moving reach task system correct place choose play later what take final there end some
who has have other its remaining all two open more test use keep change single lose""".split())
TOKEN = re.compile(r"[a-z]{3,}|[\u3400-\u9fff]+")
SENTENCE = re.compile(r"[^。！？.!?;\n；]{2,}")
LIMIT = 340
FLOOR = 0.145


def stem(word):
    if word.endswith("ies") and len(word) > 4:
        return word[:-3]+"y"
    if word.endswith(("ches", "shes", "sses", "xes")):
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us")):
        word = word[:-1]
    for suffix in ("ing", "ed"):
        if word.endswith(suffix) and len(word)-len(suffix) >= 3:
            word = word[:-len(suffix)]
            if word.endswith(("pp", "nn", "tt", "gg", "mm")):
                word = word[:-1]
            break
    return word[:-1] if len(word) > 3 and word.endswith("e") else word


def tokens(text, offset=0):
    for match in TOKEN.finditer(text):
        word = match.group()
        if word.isascii():
            root = stem(word)
            if word not in STOP and root not in STOP:
                yield root, offset + match.start(), offset + match.end()
        else:
            for i in range(len(word)-1):
                pos = offset + match.start() + i
                yield word[i:i+2], pos, pos+2


def unit(features):
    norm = sqrt(fsum(x*x for x in features.values())) or 1.0
    return {k: v/norm for k, v in features.items()}


LINK = re.compile(r"\b(?:it|its|this|that|those|these|their|them|there|him|her|another|"
                  r"then|afterwards|now|next|across|below|above)\b|[\u5b83\u4ed6\u5979\u6b64\u8be5\u5176]|\u7136\u540e|\u63a5\u7740|\u968f\u540e|\u518d|\u5bf9\u9762")


UNSET = re.compile(r"\b(?:undecided|unspecified|not yet defined)\b|\u6682\u65e0|\u5c1a\u65e0|\u5c1a\u672a|\u672a\u5b9a|\u5f85\u5b9a|\u8fd8\u6ca1", re.I)


def axis_terms(term):
    if " " in term:
        return [term]
    return [t for t, _, _ in tokens(term)]


def spans(text, phrases):
    """One sentence or a pair of adjacent sentences in the same paragraph."""
    text = text[:6000]
    clean = re.sub(r"(?m)^#{1,6} [^\n]*", lambda m: " "*len(m[0]), text)
    clean = affirmed(clean)
    clean = re.sub(r"[^,，。.!?！？;；\n]+",
                   lambda m: " "*len(m[0]) if UNSET.search(m[0]) else m[0], clean)
    clean = "".join(c.lower() if c.isascii() else c for c in clean)
    last = None
    count = 0
    for match in SENTENCE.finditer(clean):
        for pos in range(match.start(), match.end(), LIMIT):
            end = min(match.end(), pos+LIMIT)
            current = list(tokens(clean[pos:end], pos))
            current.extend((m[1], m.start(), m.end()) for m in phrases.finditer(clean, pos, end))
            if not current:
                last = None
                continue
            yield current
            if last and end-last[0] <= LIMIT and LINK.search(clean[pos:end]) and not re.search(
                    r"\n[ \t\r]*\n|#{1,6}|[;；]", text[last[1]:pos]):
                yield last[2]+current
            last = pos, end, current
            count += 1
            if count >= 36:
                return


def independent(axes, spans_by_axis):
    for a in axes:
        for b in axes:
            if a >= b or a.split(".")[0] != b.split(".")[0]:
                continue
            if any(x[1] <= y[0] or y[1] <= x[0] for x in spans_by_axis[a] for y in spans_by_axis[b]):
                return True
    return False


def contexts(data):
    """Align equivalent action and object dimensions across the two languages."""
    axes = defaultdict(set)
    memberships = defaultdict(set)
    for name, rules in data["signals"].items():
        for group in rules:
            for i, terms in enumerate(group):
                axis = name+"."+str(i)
                for term in terms:
                    for token in axis_terms(term):
                        axes[token].add(axis)
                memberships["items/"+name].add(axis)
        if data["items"][name]["role"] == "loop":
            guides = {data["rules"]["terms"][name]["guide"], *data["associations"].get(name, [])}
            for guide in guides:
                memberships["guides/"+guide].update(memberships["items/"+name])
    return axes, memberships


class Index:
    def __init__(self, data):
        self.axes, mapping = contexts(data)
        self.required = {name: mapping["items/"+name] for name in data["items"]}
        phrases = sorted((t for t in self.axes if " " in t), key=lambda t: (-len(t), t))
        self.phrases = re.compile(r"\b(" + "|".join(map(re.escape, phrases)) + r")s?\b")
        self.docs = {}
        self.heads = {}
        self.visible = defaultdict(set)
        self.features = defaultdict(set)
        for domain in ("items", "guides"):
            for key, paragraph in data["prototypes"][domain].items():
                ref = domain+"/"+key
                words = {t for s in paragraph.values() for t, _, _ in tokens(s.lower())}
                self.docs[ref] = words
                if domain == "items":
                    heads = {next((t for t, _, _ in tokens(s.lower())), "") for s in paragraph.values()}
                    for rule in data["signals"][key]:
                        heads.update(t for term in rule[0] for t in axis_terms(term))
                    self.heads[ref] = heads
                for term in words:
                    self.visible[term].add(ref)
                for dim in mapping[ref]:
                    self.features[dim].add(ref)
        self.weights = {k: 1+log((1+len(self.docs))/(1+len(v))) for k,v in self.visible.items()}
        self.lex = {ref: unit({w: self.weights[w] for w in words})
                    for ref, words in self.docs.items()}
        self.concept = {ref: unit({a: 1 for a in mapping[ref]}) for ref in self.docs}

    def search(self, text, semantic=True):
        found = {}
        for window in spans(text, self.phrases):
            for ref, match in self._score(window, semantic):
                if ref not in found or match["score"] > found[ref]["score"]:
                    found[ref] = match
        return sorted(found.items(), key=lambda e: (-e[1]["score"], e[0]))

    def _score(self, window, semantic):
        words = {}
        for token, start, end in window:
            words.setdefault(token, (start, end))
        literal = unit({w: self.weights[w] for w in words if w in self.visible})
        activation = Counter()
        spans_by_axis = defaultdict(list)
        targets = defaultdict(dict)
        for w, position in words.items():
            for ref in sorted(self.visible.get(w, ())):
                targets[ref][w] = position
            if not semantic:
                continue
            for dim in sorted(self.axes.get(w, ())):
                spans_by_axis[dim].append(position)
                activation[dim] = max(activation[dim], 1/sqrt(len(self.axes[w])))
                for ref in sorted(self.features[dim]):
                    targets[ref][w] = position
        vector = unit(activation)
        for ref, positions in targets.items():
            spans_used = []
            for a, b in sorted(positions.values()):
                if not spans_used or a >= spans_used[-1][1]:
                    spans_used.append([a, b])
            if len(spans_used) < 2:
                continue
            direct = fsum(literal.get(w, 0)*self.lex[ref].get(w, 0) for w in positions)
            dims = sorted(d for d in self.concept[ref].keys() & vector.keys()
                          if self.required[d.split(".")[0]] <= vector.keys())
            sim = fsum(vector[d]*self.concept[ref][d] for d in dims)
            if ref in self.heads and not self.heads[ref].intersection(positions):
                continue
            if not independent(dims, spans_by_axis):
                sim = 0
            minimum = len(self.concept[ref]) if ref in self.heads else 2
            if not sim and len(self.docs[ref].intersection(positions)) < minimum:
                continue
            score = max(direct, 0.65*sim + 0.35*direct)
            if score >= FLOOR:
                yield ref, dict(score=round(score, 6), lexical=round(direct, 6),
                                semantic=round(sim, 6), axes=dims if sim else [],
                                spans=spans_used[:6])
