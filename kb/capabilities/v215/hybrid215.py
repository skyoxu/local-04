"""Local v2.15 candidate generation. ADR-0040, ADR-0045."""
from collections import Counter, defaultdict
from math import log1p
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v214"))
import evaluate214 as base

LIMIT = 30
HAN = r"[\u3400-\u9fff]+"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def terms(text, lang):
    require(lang in ("zh", "en") and isinstance(text, str) and 0 < len(text) <= 8192,
            "invalid language or text length")
    require(bool(base.HAN.search(text)) == (lang == "zh"), "query/catalog language mismatch")
    tokens = []
    for word in re.findall(HAN + r"|[a-z0-9]+", text.casefold()):
        if base.HAN.match(word):
            tokens.extend(word)
            tokens.extend(word[i:i+2] for i in range(len(word)-1))
        else:
            tokens.append(word)
    require(tokens, "no searchable tokens")
    return tokens


class BM25:
    def __init__(self, texts, lang):
        self.lang = lang
        counts = [Counter(terms(text, lang)) for text in texts]
        require(counts, "empty corpus")
        avg = sum(c.total() for c in counts) / len(counts)
        df = Counter(term for c in counts for term in c)
        self.weights = defaultdict(list)
        for doc, freq in enumerate(counts):
            norm = 1.2 * (0.25 + 0.75 * freq.total() / avg)
            for term, tf in freq.items():
                idf = log1p((len(counts) - df[term] + 0.5) / (df[term] + 0.5))
                self.weights[term].append((doc, idf * tf * 2.2 / (tf + norm)))

    def rank(self, query):
        scores = Counter()
        for term in dict.fromkeys(terms(query, self.lang)):
            for doc, score in self.weights.get(term, ()):
                scores[doc] += score
        return sorted(scores, key=lambda i: (-scores[i], i))[:LIMIT]


def fuse(dense, lexical):
    scores = Counter()
    for votes in (dense, lexical):
        for rank, doc in enumerate(votes[:LIMIT], 1):
            scores[doc] += 1 / (60 + rank)
    # Equal scores preserve first occurrence, with the dense list visited first.
    return sorted(scores, key=scores.get, reverse=True)[:LIMIT]

def catalog(mode, lang):
    require(mode in ("author", "evaluation") and lang in ("zh", "en"), "bad scope")
    _, view = base.verified(base.RELEASES / "v2.14" / mode, base.trusted(mode))
    base.check_data(view)
    require(view["mode"] == mode, "snapshot mismatch")
    ids, texts = base.corpus(view, lang, "summary")
    require(len(set(ids)) == len(ids) == len(view["definitions_zh"]), "bad definition set")
    return view, ids, texts


class Index:
    def __init__(self, mode, lang, model, hybrid):
        self.view, self.ids, self.texts = catalog(mode, lang)
        self.refs = {self.view["nodes"][ref]["id"]: ref for ref in self.view["definitions_zh"]}
        self.lang = lang
        self.lex = BM25(self.texts, lang) if hybrid else None
        self.encode, self.np = base.prepare(model, HERE)
        self.vectors = self.np.vstack([self.encode(self.texts[i:i+12], "passage")
                                       for i in range(0, len(self.texts), 12)])
        require(self.vectors.shape == (len(self.ids), 384), "invalid E5 passage shape")

    def recall(self, query):
        terms(query, self.lang)
        q = self.encode([query], "query")
        require(q.shape == (1, 384), "invalid E5 query shape")
        sim = (self.vectors * q[0]).sum(1)
        require(self.np.isfinite(sim).all(), "nonfinite similarity")
        dense = self.np.argsort(-sim, kind="stable")[:LIMIT].tolist()
        lexical = self.lex.rank(query) if self.lex else []
        return dense, lexical, fuse(dense, lexical), sim[dense].tolist()
