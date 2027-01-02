"""Offline bilingual retrieval by labels, evidence text and gameplay roles. ADR-0040, ADR-0070, ADR-0071."""
from collections import defaultdict
from dataclasses import dataclass, replace
from math import log
import re
import unicodedata

if __package__:
    from . import fragments
else:
    import fragments

WORDS = re.compile(r"[a-z0-9]+|[\u3400-\u9fff]+")
STOP = set(("a an are as at and by be being can could do does did for from have has if in into "
            "is it its of on or only that the this their they then to with while when will after "
            "before must may not any no one each you your player players during using game "
            "character action allows without able through every how which who up than per").split())

def norm(text):
    return ' '.join(WORDS.findall(unicodedata.normalize('NFKC', text).casefold()))


def contains(text, label):
    if not label:
        return False
    if label[0].isascii() and label[-1].isascii():
        return ' ' + label + ' ' in ' ' + text + ' '
    return label in text


class Vocabulary:
    """One immutable input text per reader, also used to compute its pin."""

    def __init__(self, text):
        self.roles = defaultdict(set)
        for row in text.splitlines():
            role, code, en, zh = row.split('|')
            if role not in ('action', 'object', 'condition', 'effect') or not code.strip():
                raise ValueError('Invalid concept')
            for item in (en + ',' + zh).split(','):
                key = norm(item)
                if not key:
                    raise ValueError('Empty concept term')
                self.roles[key].add(role + ':' + code)
        self.phrases = max(len(key.split()) for key in self.roles)
        self.width = max(len(key) for key in self.roles if not key.isascii())


def tokens(text, vocab):
    words = text.split()
    terms, roles = set(), set()
    for i, word in enumerate(words):
        if word.isascii():
            if len(word) >= 2 and word not in STOP:
                terms.add(word)
            for size in range(1, min(len(words) - i, vocab.phrases) + 1):
                roles.update(vocab.roles.get(' '.join(words[i:i + size]), ()))
            continue
        for start in range(len(word)):
            for size in range(1, min(len(word) - start, vocab.width) + 1):
                piece = word[start:start + size]
                if size in (2, 3):
                    terms.add(piece)
                roles.update(vocab.roles.get(piece, ()))
    if re.search(r"(?:\u81ea\u5df1|\u81ea\u884c)(?:\u671d|\u5411|\u5bf9).{0,12}(?:\u5f00\u706b|\u5c04\u51fb|\u653b\u51fb)", text):
        roles.add('condition:automatic')
    if re.search(r"\bevery \d+ (?:seconds?|ticks?|turns?|frames?)\b|\u6bcf\s*\d+\s*[\u79d2\u5e27]", text):
        roles.add('condition:periodic')
    return terms, roles


@dataclass(frozen=True)
class Hit:
    score: float
    basis: str
    field: str
    matched: str
    signals: tuple = ()
    negated: bool = False
    span: tuple = ()
    missing: tuple = ()
    question: bool = False
    effect: str = ''
    pieces: tuple = ()

    @property
    def weak(self):
        return (self.negated or self.question or self.basis == 'partial'
                or 'condition:automatic' in self.missing or self.effect == 'insufficient')

    def parts(self):
        return self.pieces or (self,)

    def proof(self):
        return dict(basis=self.basis, field=self.field, matched=self.matched, unmatched_roles=list(self.missing),
                    signals=list(self.signals), negated=self.negated, question=self.question, input_span=list(self.span),
                    relation='insufficient' if self.weak else 'related', strength='reference' if self.weak else 'candidate')


def combine(hits):
    """Present one actual observation; preserve other observations in source order."""
    if len(hits) == 1:
        return hits[0]
    primary = max(hits, key=lambda h: (not h.weak, h.score))
    return replace(primary, pieces=tuple(hits))


def observe(hit, part, missing=()):
    return replace(hit, span=part.span, negated=part.negated, question=part.question, missing=missing)


class Corpus:
    """Store identical instance bodies once. Expand references only after matching."""

    def __init__(self, vocab):
        self.vocab = vocab
        self.posts = defaultdict(list)
        self.texts = {}
        self.exact = defaultdict(list)
        self.owners = defaultdict(list)
        self.weights = {}

    def add(self, owner, fields):
        normalized = tuple((name, norm(value)) for name, value in fields if value)
        self.owners[normalized].append(owner)
        if len(self.owners[normalized]) != 1:
            return
        code = len(self.texts)
        terms, roles, labels = set(), set(), set()
        for field, value in normalized:
            if not value:
                continue
            self.exact[value].append((code, field))
            lex, tags = tokens(value, self.vocab)
            terms.update(lex)
            roles.update(tags)
            if field != 'summary' and field != 'zh.summary':
                labels.update(tags)
        self.texts[code] = (normalized, terms, roles, labels)
        for term in terms | roles:
            self.posts[term].append(code)

    def finish(self):
        self.weights = {term: 1 + log((len(self.texts) + 1) / (1 + len(rows)))
                        for term, rows in self.posts.items()}

    def exact_hits(self, query):
        for code, field in self.exact.get(query, ()):
            if field in ('title', 'zh.title'):
                hit = Hit(1600, 'title', field, query)
            elif field in ('summary', 'zh.summary'):
                hit = Hit(1500, 'body', field, query)
            else:
                hit = Hit(1550, 'alias', field, query)
            yield code, hit

    def score(self, code, query, terms, roles, total):
        fields, lex, tags, labels = self.texts[code]
        common, shared = terms & lex, roles & tags
        phrase = max(((len(v), f, v) for f, v in fields
                      if not f.endswith('summary') and len(v) >= (4 if v.isascii() else 2)
                      and contains(query, v)), default=None)
        if not phrase and len(common) < 2 and len(shared) < 2:
            if len(query) >= (3 if query.isascii() else 2) and terms:
                for name, value in fields:
                    if not name.endswith('summary') and contains(value, query):
                        return Hit(410, 'partial', name, value)
            if shared and len(roles) == 1:
                for name, value in fields:
                    if not name.endswith('summary') and shared == self.vocab.roles.get(value):
                        return Hit(505, 'partial', name, value, tuple(shared))
            return None
        coverage = len(shared) / max(1, len(roles))
        weight = sum(self.weights[t] for t in sorted(common))
        overlap = weight / max(1, total)
        if not phrase and (len(shared) < 2 or coverage < .55) and overlap < .33:
            return None
        # Do not promote a single overlapping concept duplicated by Chinese n-grams.
        if not phrase and len(shared) < 2 and len(common) < 3 and weight < 8:
            return None
        signals = tuple(sorted(shared)) + tuple(sorted(common, key=lambda t: (-self.weights[t], t))[:6])
        value = 340 * coverage + 180 * len(shared) / max(1, len(tags)) + 240 * overlap
        value += min(150, weight * 1.8) + 50 * len(labels & shared)
        if 'condition:periodic' in labels and 'condition:periodic' not in roles and not phrase:
            value *= .48
        if labels and ('condition:automatic' in roles and 'condition:automatic' not in tags
                       or {'condition:again', 'condition:air', 'action:jump'} <= roles and 'condition:again' not in tags):
            value *= .63
        if phrase:
            size, field, label = phrase
            return Hit(min(1350, value + 215 + min(140, size * 9)), 'phrase', field, label, signals)
        return Hit(min(1300, value), 'behavior' if len(shared) >= 2 else 'terms',
                   'index', query[:128], signals)

    def lookup(self, text, parts):
        query = norm(text)
        exact = {}
        for code, hit in self.exact_hits(query):
            if code not in exact or exact[code].score < hit.score:
                exact[code] = hit
        if exact:
            # Preserve complete canonical descriptions, which may span multiple sentences.
            part = parts[0] if len(parts) == 1 else fragments.fragment(text, 0, len(text))
            hits = {code: observe(hit, part) for code, hit in exact.items()}
        else:
            hits = self.by_fragment(parts)
        return {owner: hit for code, hit in hits.items() for owner in self.owners[self.texts[code][0]]}

    def by_fragment(self, parts):
        seen = defaultdict(list)
        for part in parts:
            value = norm(part.text)
            if not value:
                continue
            terms, roles = tokens(value, self.vocab)
            possible = {i for term in terms | roles for i in self.posts.get(term, ())}
            total = sum(self.weights.get(t, 4) for t in sorted(terms))
            for code in possible:
                hit = self.score(code, value, terms, roles, total)
                if hit:
                    missing = tuple(sorted(roles - self.texts[code][2]))
                    seen[code].append(observe(hit, part, missing))
        return {code: combine(hits) for code, hits in seen.items()}


def indexes(index, vocab):
    definitions = Corpus(vocab)
    maps = Corpus(vocab)
    rows, zh = index.graph['nodes'], index.graph['zh']
    for ref in sorted(index.titles):
        node = rows[ref]
        labels = sorted((index.labels[ref] - index.titles[ref]) | set(node['translations']))
        definitions.add(ref, [('title', node['title']), ('zh.title', zh[ref]['title']),
                              ('summary', node['summary']), ('zh.summary', zh[ref]['summary']),
                              *(('alias', s) for s in labels)])
    for ref in sorted(index.targets):
        # All R5 Map titles are copies of their Definition. Never count these as independent hits.
        maps.add(ref, [('summary', rows[ref]['summary']), ('zh.summary', zh.get(ref, {}).get('summary'))])
    definitions.finish()
    maps.finish()
    return definitions, maps
