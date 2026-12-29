"""Run all ablations on literal manuscript input. ADR-0040/0043/0044/0045/0065."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from ranking221 import base, grounded, sections, order, require, tagged_body
from budget219 import Index, search, protected

ARMS = ("selective", "adaptive")
STEPS = ("line", "line_evidence", "chapter", "evidence", "quota")


def selector(step):
    require(step in STEPS, "invalid step")
    return "line" if step in ("line", "line_evidence") else "chapter"


def selections(text, lang):
    plans = {"line": base.pick(text, lang), "chapter": sections(text, lang)}
    shared = {}
    for items, why in plans.values():
        require(len(items) == why.count("selected") <= base.LINES, "line limit")
        for r in items:
            key = str(r["line"])
            literal = text[r["start"]:r["end"]]
            require(literal and shared.setdefault(key, literal) == literal, "literal drift")
    return plans, shared


def scope(lang, view):
    require(lang in ("zh", "en") and view["mode"] in ("author", "evaluation"), "wrong scope")
    return dict(lang=lang, mode=view["mode"], snapshot=view["snapshot_id"],
                catalog_version=view["catalog_version"])


def check_record(row, expected, refs):
    require(row["arm"] == "selective" and all(row[k] == v for k, v in expected.items()),
            "stale route")
    require(1 <= len(row["routes"]) <= 3 and not row["reason"], "missing or extra inference")
    require(row["pool"] == row["final"] and len(set(row["pool"])) == len(row["pool"]) == 30 and
            row["picks"] == row["final"][:10] and row["refs"] == [refs[k] for k in row["pool"]],
            "wrong pool or reference")
    for part in row["routes"]:
        require(len(part["dense"]) == len(set(part["dense"])) == 30 and
                len(part["lexical"]) == len(set(part["lexical"])) <= 30 and
                all(k in refs for k in part["dense"] + part["lexical"]), "invalid route")


def bindings(rows, refs):
    active = {key for row in rows for part in row["routes"] for channel in ("dense", "lexical")
              for key in part[channel]}
    return {key: refs[key] for key in sorted(active)}


def outcome(items, records, refs, literals, arm, step):
    parts, calls = [], 0
    for item in items:
        key = str(item["line"])
        row = records[key]
        final = order(row, arm, step == "quota")
        calls += len(row["routes"])
        parts.append(dict(**item, literal=sha256(literals[key].encode()).hexdigest(),
                          final=final, routes=row["routes"]))
    top = (grounded if step in ("line_evidence", "evidence", "quota") else base.combine)(parts)
    # Store a shared route trace keyed by line number. Its offsets are
    # relative to the intact literal. Passage offsets are absolute.
    for part in parts:
        del part["routes"]
    return dict(passages=parts, calls=calls, top=top, refs=[refs[r["id"]] for r in top],
                status="candidate" if top else "unresolved")


def project(text, digest, lang, view, refs, records):
    plans, literals = selections(text, lang)
    require(literals.keys() == records.keys(), "unaccounted inference")
    expected = scope(lang, view)
    for row in records.values():
        check_record(row, expected, refs)
    results = {}
    for arm in ARMS:
        results[arm] = {step: outcome(plans[selector(step)][0],
                                      records, refs, literals, arm, step) for step in STEPS}
    return dict(**expected, sha256=digest, characters=len(text), lines=len(plans["line"][1]),
                h2_eligible=False, records=records, bindings=bindings(records.values(), refs),
                calls=sum(len(r["routes"]) for r in records.values()),
                counts={k: dict(Counter(why)) for k, (_, why) in plans.items()}, results=results)


def retrieve(index, q):
    if not tagged_body(q, index.lang):
        return search(index, q, "selective")
    # A labelled rule is indivisible. The original includes the label.
    hit = protected(index, q)
    trace = {k: hit[k] for k in ("dense", "lexical", "similarities", "final")}
    route = dict(trace, kind="original", start=0, end=len(q))
    return dict(**scope(index.lang, index.view), arm="selective", decision="label", reason="",
                routes=[route], pool=hit["final"], final=hit["final"],
                picks=hit["picks"], refs=hit["refs"])


def inspect_file(path, index):
    text, digest = base.read_file(path)
    _, literals = selections(text, index.lang)
    records = {n: retrieve(index, q) for n, q in literals.items()}
    return project(text, digest, index.lang, index.view, index.refs, records)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("mode", choices=("author", "evaluation"))
    parser.add_argument("lang", choices=("zh", "en"))
    parser.add_argument("model", type=Path)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    index = Index(args.mode, args.lang, args.model, True)
    for path in args.files:
        print(json.dumps(inspect_file(path, index), allow_nan=False, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
