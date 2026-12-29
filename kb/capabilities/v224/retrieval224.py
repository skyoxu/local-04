"""Offline CLI for same-language manuscripts or unlabelled controls. ADR-0040/0043/0044/0045."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from behavior224 import ARMS, HERE, rankings, shortlist, require
from evidence223 import METHODS, combine, prepare
from manuscript221 import bindings, check_record, retrieve, scope
from ranking221 import base
from budget219 import Index, search
from worker221 import queries

sys.path.insert(0, str(HERE.parent / "v216"))
from benchmark216 import sample, peak_mib
from rerank216 import BGE


def digest(text):
    return sha256(text.encode()).hexdigest()


def context(text, lang, document):
    if not document:
        return [], {}, {"1": text}, {}, ["1"]
    rows, plans, literals, audit = prepare(text, lang)
    eligible = [str(r["line"]) for r in plans["supplement"][0]]
    return rows, plans, literals, audit, eligible


def score_batch(model, selected, literals, corpus):
    result = {}
    for line, keys in selected.items():
        scores = model.score(literals[line], [corpus[k] for k in keys])
        result[line] = dict(zip(keys, scores, strict=True))
    return result


def group(name, plan, rows, text, orders, records, refs):
    results = {}
    for arm in ARMS if name == "supplement" else ("original",):
        parts = []
        for item in plan[0]:
            k = str(item["line"])
            q = text[item["start"]:item["end"]]
            parts.append(dict(**item, final=orders[k][arm], literal=digest(q),
                              routes=records[k]["routes"]))
        selected = {p["line"] for p in parts}
        skipped = [(r["line"], r["duplicate_of"]) for r in rows
                   if "duplicate_of" in r and r["line"] not in selected]
        for method in METHODS if arm == "original" else ("structure",):
            ranked = combine(parts, rows, text, method)
            for hit in ranked:
                used = set(hit["lines"] + hit.get("corroborating", []))
                hit["unqueried"] = [n for n, source in skipped if source in used]
            key = "/".join((name, method, arm))
            results[key] = dict(top=ranked, status="candidate" if ranked else "unresolved",
                                refs=[refs[x["id"]] for x in ranked])
    return results


def project(digest_value, text, ctx, records, scores, expected, refs, corpus):
    rows, plans, literals, audit, eligible = ctx
    require(set(literals) == set(records), "changed literal set")
    for row in records.values():
        require(all(type(row[k]) is type(value) for k, value in expected.items()),
                "wrong scope type")
        require(all(type(route[k]) is int for route in row["routes"] for k in ("start", "end")),
                "invalid coordinate type")
        if plans or not row["reason"]:
            check_record(row, expected, refs)
        else:
            require(all(row[k] == v for k, v in expected.items()) and row["arm"] == "selective"
                    and not any(row[k] for k in ("pool", "final", "picks", "refs", "routes")),
                    "wrong refusal")
    selected = shortlist(eligible, records)
    require(scores.keys() == selected.keys() and
            all(list(scores[k]) == keys for k, keys in selected.items()), "changed model pairs")
    orders, contracts = {}, {}
    for k, q in literals.items():
        orders[k], contracts[k] = rankings(records[k], q, corpus, scores.get(k, {}))
    results, steps = {}, {}
    for strategy, plan in plans.items():
        results.update(group(strategy, plan, rows, text, orders, records, refs))
        lines = [r["line"] for r in plan[0]]
        calls = sum(len(records[str(i)]["routes"]) for i in lines)
        require(len(lines) <= base.LINES and calls <= 3 * len(lines), "budget exceeded")
        steps[strategy] = dict(lines=lines, reasons=plan[1], calls=calls)
    return dict(**expected, sha256=digest_value, characters=len(text), h2_eligible=False,
                ledger=rows, plans=steps, audit=audit, records=records,
                bindings=bindings(records.values(), refs), scores=scores,
                pairs=sum(len(x) for x in scores.values()), contracts=contracts, orders=orders,
                calls=sum(len(r["routes"]) for r in records.values()), results=results,
                status="candidate" if any(records[k]["pool"] for k in eligible) else "unresolved")


class Local:
    """Index and cross-encoder are private to a single mode and language."""
    def __init__(self, mode, lang, e5, bge):
        self.index, self.load = sample(lambda: Index(mode, lang, e5, True))
        self.corpus = dict(zip(self.index.ids, self.index.texts, strict=True))
        self.expected = scope(lang, self.index.view)
        self.bge_path = bge
        self.model = None

    def inspect(self, text, digest_value, document):
        index = self.index
        times = dict(index=self.load)
        self.load = None
        ctx, times["scan"] = sample(lambda: context(text, index.lang, document))
        _, _, literals, _, eligible = ctx

        def search_batch():
            return {k: retrieve(index, q) if document else search(index, q, "selective")
                    for k, q in literals.items()}

        records, times["recall"] = sample(search_batch)
        chosen = shortlist(eligible, records)
        times["load_bge"] = None
        if chosen and self.model is None:
            self.model, times["load_bge"] = sample(lambda: BGE(self.bge_path))
        logits, times["bge"] = sample(lambda: score_batch(self.model, chosen, literals, self.corpus))
        row, times["project"] = sample(lambda: project(
            digest_value, text, ctx, records, logits, self.expected, index.refs, self.corpus))
        return dict(report=row, timing=times, peak_mib=peak_mib())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("mode", choices=("author", "evaluation"))
    parser.add_argument("lang", choices=("zh", "en"))
    parser.add_argument("e5", type=Path)
    parser.add_argument("bge", type=Path)
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("files", type=Path, nargs="*")
    args = parser.parse_intermixed_args()
    require(bool(args.files) != args.controls, "choose files or controls")
    if args.controls:
        inputs = ((q, digest(q)) for q in queries(sys.stdin.buffer.read()))
    else:
        inputs = (base.read_file(path) for path in args.files)
    local = Local(args.mode, args.lang, args.e5, args.bge)
    for text, value in inputs:
        result = local.inspect(text, value, not args.controls)
        print(json.dumps(result, allow_nan=False, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
