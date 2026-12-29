"""Opt-in budgeted literal contexts. ADR-0040, ADR-0043, ADR-0044, ADR-0045."""
import argparse
from pathlib import Path
import json
import re
from types import SimpleNamespace
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v218"))
from context218 import BLOCK, HARD, GAME, Index, LIMIT, WINDOW, merge, plan, protected, require

ARMS = ("local", "selective", "rerank", "adaptive")


def schedule(query, spans, first, arm):
    """Decide only after seeing the original. Never widen a literal span."""
    if not spans:
        return "refused", []
    if len(spans) == 1:
        return "atomic", []
    if arm in ("local", "rerank"):
        return "all", spans[1:]
    # Spacing can hide a multiword exception. A bare "but" is ambiguous
    # between contrast and exemption, so leave the entire sentence intact.
    if BLOCK.search(" ".join(query.split())) or re.search(r"\bbut\b", query, re.I):
        return "atomic", []
    dense, lexical = first["dense"], first["lexical"]
    if dense[0] in lexical[:3] or len(set(dense[:5]).intersection(lexical[:5])) >= 2:
        return "agreement", []

    # Rank action/effect evidence ahead of bare clauses. When possible
    # cover two different roles. Restore original order for stable fusion.
    def priority(span):
        kind, left, right = span
        signals = len({m[0].casefold() for m in GAME.finditer(query[left:right])})
        return (kind == "clause", -signals, kind == "condition", left)

    choices = sorted(spans[1:], key=priority)
    best = choices[0]
    selected = [best]
    # A distant effect cannot serve as the complement of this action.
    same = [s for s in choices[1:] if not HARD.search(
        query, min(s[2], best[2]), max(s[1], best[1]))]
    if same:
        other = next((s for s in same if s[0] != best[0] and s[0] != "clause"), same[0])
        selected.append(other)
    return "ambiguous", sorted(selected, key=lambda s: s[1])


def rerank(routes, pool):
    """Reciprocal rank votes, with a shared cap for correlated local queries."""
    if not routes:
        return []
    raw = routes[0]
    guard = set(raw["dense"][:5] + raw["lexical"][:3])

    def votes(part):
        scores = {}
        for ranking in (part["dense"], part["lexical"]):
            for rank, key in enumerate(ranking, 1):
                scores[key] = scores.get(key, 0) + 1 / (WINDOW + rank)
        return scores

    original = votes(raw)
    local = [votes(p) for p in routes[1:]]
    # A repeated phrase cannot earn extra votes by repetition. Strong
    # single-route leaders remain competitive with lower two-route hits.
    def score(key):
        best = max((v.get(key, 0) for v in local), default=0)
        return original.get(key, 0) + best / 2

    order = sorted(pool, key=score, reverse=True)
    candidates = [k for k in order if k not in guard]
    chosen = guard.union(candidates[:WINDOW - len(guard)])
    head = [k for k in order if k in chosen]
    head.remove(raw["dense"][0])
    final = [raw["dense"][0], *head, *(k for k in order if k not in chosen)]
    require(len(chosen) == WINDOW and len(final) == LIMIT and set(final) == set(pool),
            "candidate pool changed")
    return final


def search(index, query, arm="adaptive"):
    require(arm in ARMS, "invalid strategy")
    reason, spans = plan(query, index.lang, "local")
    routes = []

    def add(span):
        kind, start, end = span
        result = protected(index, query[start:end])
        routes.append(dict(kind=kind, start=start, end=end, dense=result["dense"],
                           lexical=result["lexical"], similarities=result["similarities"],
                           final=result["final"]))

    if spans:
        add(spans[0])
    decision, extra = schedule(query, spans, routes[0] if routes else None, arm)
    for span in extra:
        add(span)
    pool = merge(routes)
    final = rerank(routes, pool) if arm in ("rerank", "adaptive") else pool
    return dict(arm=arm, lang=index.lang, mode=index.view["mode"], snapshot=index.view["snapshot_id"],
                catalog_version=index.view["catalog_version"], reason=reason, routes=routes,
                decision=decision, pool=pool, final=final, picks=final[:WINDOW],
                refs=[index.refs[key] for key in final])


def query_once(mode, lang, model, query, arm):
    """Validate before loading weights. Even empty replies name a verified view."""
    require(arm in ARMS, "invalid strategy")
    reason, _ = plan(query, lang, "local")
    if reason:
        from hybrid215 import catalog
        view, _, _ = catalog(mode, lang)
        index = SimpleNamespace(view=view, lang=lang, refs={})
    else:
        index = Index(mode, lang, model, True)
    return search(index, query, arm)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("author", "evaluation"))
    cli.add_argument("lang", choices=("zh", "en"))
    cli.add_argument("model", type=Path)
    cli.add_argument("query")
    cli.add_argument("--arm", choices=ARMS, default="adaptive")
    args = cli.parse_args()
    row = query_once(args.mode, args.lang, args.model, args.query, args.arm)
    print(json.dumps(row, ensure_ascii=False, allow_nan=False))
