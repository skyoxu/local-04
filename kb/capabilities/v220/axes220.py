"""Paired controls and full-depth recall attribution. ADR-0040/0043/0045."""
import argparse
from collections import Counter
import json
from pathlib import Path

from inputs220 import ARMS, HERE, code, digest, panel, prior, rank, require, save, targets
from budget219 import Index, search
from hybrid215 import terms
from score219 import checked, checked_receipts
from progress220 import journal

PAIRS = "b1a4ac10e01388c042cf8ef46e15891e812cdc06832e204a92b600f89c805c6c"


def contrast(order, expected, alternative):
    require(expected and alternative and expected.isdisjoint(alternative), "ambiguous judgment")
    head = set(order[:10])
    return bool(head & expected), bool(head & alternative), not order


def definitions(support):
    raw = (HERE / "pairs.json").read_bytes()
    require(digest(raw) == PAIRS, "changed contrast definitions")
    data = json.loads(raw)
    specific = {key: set(ids) for key, ids in data["definitions"].items()}
    require(set(specific) == {r[k] for r in data["pairs"] for k in (1, 4)}, "missing target")
    require(all(ids and ids <= support[key] for key, ids in specific.items()), "invalid definition")
    return specific


def probes(lang, support):
    raw = (HERE / "pairs.json").read_bytes()
    require(digest(raw) == PAIRS, "paired controls changed")
    rows = json.loads(raw)["pairs"]
    require(len(rows) == 16 and lang in ("zh", "en"), "invalid control panel")
    seen = set()
    for number, (kind, left, zh1, en1, right, zh2, en2) in enumerate(rows):
        require(kind in ("actor", "condition", "scope", "effect"), "invalid control type")
        contrast([], support[left], support[right])
        a, b = (zh1, zh2) if lang == "zh" else (en1, en2)
        for text, target, other in ((a, left, right), (b, right, left)):
            terms(text, lang)
            require(text not in seen, "duplicate input")
            seen.add(text)
            yield number, kind, text, target, other


def controls(index, support, arm):
    specific = definitions(support)
    rows = []
    for n, (number, kind, text, target, other) in enumerate(probes(index.lang, support)):
        result = search(index, text, arm)
        good, bad, refused = contrast(result["final"], support[target], support[other])
        require(refused == bool(result["reason"]), "unstated refusal")
        exact, intruder, _ = contrast(result["final"], specific[target], specific[other])
        rows.append(dict(exact=exact, other_exact=intruder, clean_exact=exact and not intruder,
                         side="alternative" if n % 2 else "positive",
                         pair=number, kind=kind, target=target, excluded=other, present=good,
                         intrusion=bad, both=good and bad, clean=good and not bad, refused=refused,
                         rank=rank(result["final"], support[target]),
                         wrong_rank=rank(result["final"], support[other]),
                         refs=result["refs"], decision=result["decision"]))

    def tally(cases):
        return {k: sum(r[k] for r in cases) for k in
                ("present", "intrusion", "both", "clean", "refused", "exact", "other_exact", "clean_exact")}

    return dict(rows=rows, positive=tally(rows[::2]), alternative=tally(rows[1::2]), **tally(rows))


def lexical_order(bm, text):
    # Reuse the actual BM25 weights, retaining all positive scores, including ties.
    scores = Counter()
    for term in dict.fromkeys(terms(text, bm.lang)):
        for pos, weight in bm.weights.get(term, ()):
            scores[pos] += weight
    return sorted(scores, key=lambda i: (-scores[i], i))


def uncut(index, text):
    vector = index.encode([text], "query")[0]
    similarities = (index.vectors * vector).sum(1).tolist()
    dense = sorted(range(len(similarities)), key=lambda i: -similarities[i])
    lexical = lexical_order(index.lex, text)
    return ([index.ids[k] for k in dense], [index.ids[k] for k in lexical],
            [similarities[k] for k in dense[:30]])


def branch(index, text, part, accepted, cache):
    q = text[part["start"]:part["end"]]
    if q not in cache:
        cache[q] = uncut(index, q)
    dense, lex, sim = cache[q]
    require(dense[:30] == part["dense"] and lex[:30] == part["lexical"] and
            sim == part["similarities"], "rank reconstruction failed")
    return dict(kind=part["kind"], start=part["start"], end=part["end"],
                dense=rank(dense, accepted), lexical=rank(lex, accepted),
                fused=rank(part["final"], accepted))


def stage(final, parts):
    if not parts:
        return "refused"
    if final:
        return "hit" if final <= 10 else "tail"
    if any(p["fused"] for p in parts):
        return "merge"
    if any(p["dense"] <= 30 or 0 < p["lexical"] <= 30 for p in parts):
        return "route_fusion"
    return "cutoff"


def diagnose(index, support, worker, cache):
    rows = []
    for (group, item), actual in zip(panel(index.lang), worker["rows"][::2], strict=True):
        if item["support"] != 1:
            continue
        text, _ = prior.line_at(item, "line", group)
        accepted = support.get(item["target"], set())
        require((group, item["i"], "line") == (actual["group"], actual["i"], actual["key"]),
                "incorrect original")
        routes = [branch(index, text, part, accepted, cache) for part in actual["routes"]]
        final = rank(actual["final"], accepted)
        loss = stage(final, routes) if accepted else "unbound"
        rows.append(dict(group=group, i=item["i"], target=item["target"],
                         rank=final, stage=loss, routes=routes))
    return dict(counts=dict(Counter(r["stage"] for r in rows)), rows=rows)


def run(folder, model, output, emit):
    identity = code() | {"progress220.py": digest((HERE / "progress220.py").read_bytes())}
    emit("baseline")
    stamps = checked_receipts(folder)
    evidence = {}
    for lang in ("zh", "en"):
        index = Index("author", lang, model, True)
        fp = digest(json.dumps((index.ids, index.texts)).encode())
        require(fp == prior.manifest()["index"][lang], "wrong language index")
        support = targets(index.view, index.ids)
        cache, seen = {}, {}
        expected = sum(item["support"] == 1 for _, item in panel(lang))
        evidence[lang] = {}
        for arm in ARMS:
            tag = arm + "-" + lang
            emit("coverage", arm=arm, lang=lang)
            worker = checked(folder, tag, stamps[tag], lang, arm, index.view, index.ids, index.lex, seen)
            trace = diagnose(index, support, worker, cache)
            require(len(trace["rows"]) == expected, "denominator")
            emit("pairs", arm=arm, lang=lang)
            evidence[lang][arm] = dict(hard=controls(index, support, arm), coverage=trace,
                                       worker=stamps[tag], index=fp)
            print(lang, arm, trace["counts"], flush=True)
    require(identity == (code() | {"progress220.py": digest((HERE / "progress220.py").read_bytes())})
            and checked_receipts(folder) == stamps, "source or receipt drift")
    save(output, dict(sources=identity, snapshot=prior.manifest()["snapshot"], results=evidence))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="intact v2.19 trial directory")
    cli.add_argument("model", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with journal(args.output.with_suffix(".progress")) as log:
        run(args.folder, args.model, args.output, log)
