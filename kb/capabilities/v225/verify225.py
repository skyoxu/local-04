"""Reconstruct projections and re-open real references. ADR-0040/0043/0044/0045/0065."""
from collections import Counter
import json
import math
from pathlib import Path

from measure225 import arguments, inputs, panels, seal, emitted, save, require, hashfile, canonical
from measure225 import validate_e5, verified
from trial225 import HERE, key, project, prepare
from analysis225 import annotations, agreement, audit, adjudicate, features, ANNOTATIONS
from verify224 import Replay, changes, verify_reader
from ranking221 import tagged_body
from assess221 import replay_label
from score219 import replay
from inputs220 import source, panel
from compare221 import documents


def observation_order(literals, records):
    # Canonical JSON sorts numeric keys as strings. Reconstruct the original query order
    # from the immutable source plan. Do not sort, discard or rewrite any returned edges.
    require(literals.keys() == records.keys(), "wrong observation set")
    return {n: records[n] for n in literals}


def readback(raw, path, decisions, row, verifier):
    text = raw.decode("utf-8-sig")
    ctx = prepare(raw, verifier.lang, decisions)
    records = observation_order(ctx[2], row["records"])
    rebuilt = project(raw, key(Path(path).as_posix()), ctx, records, verifier.expected,
                      verifier.refs, verifier.corpus)
    require(canonical(rebuilt) == canonical(row), "changed projection or binding")
    for n, literal in ctx[2].items():
        result = row["records"][n]
        if tagged_body(literal, verifier.lang):
            replay_label(result, literal, verifier.ids, verifier.lex, verifier.index, verifier.seen)
        else:
            replay(result, literal, verifier.lang, "selective", verifier.ids, verifier.refs,
                   verifier.lex, verifier.index, verifier.seen)
    return ctx


def clocks(receipt, stats, first):
    def valid(x):
        return type(x) in (int, float) and math.isfinite(x) and x >= 0

    times, peak = receipt["times"], receipt["peak_mib"]
    require(set(times) == {"index", "scan", "run", "build"} and
            valid(peak) and peak > 0 and (times["index"] is not None) == first, "missing cost")
    stats["peak_mib"] = max(stats["peak_mib"], peak)
    for phase, timing in times.items():
        if timing is None:
            require(phase == "index" and not first, "missing timing")
            continue
        require(set(timing) == {"cpu_ms", "wall_ms"} and all(map(valid, timing.values())), "bad clock")
        for k, value in timing.items():
            stats[phase + "_" + k] += value


def record(data, ctx, group, item, text, verifier, label, rows, multi, opens):
    for name, hit, measures in adjudicate(group, item, data, ctx, text, verifier.support, label):
        rows.setdefault(name, []).append(hit)
        multi.setdefault(name, Counter()).update(measures)
    for case in data["cases"].values():
        for top in case["ranking"].values():
            opens.update(verifier.refs[r["id"]] for r in top[:10])


def score(folder, e5, generated, mode, lang, labels):
    cmd, payload, cases, panel = inputs(mode, lang, e5, generated)
    raw = emitted(folder / (mode + "-" + lang), cmd, False, payload)
    verifier = Replay(panel, lang, {})
    totals, behavior, catalog = Counter(), Counter(), Counter()
    for q in verifier.corpus.values():
        catalog.update(features(q))
    records, multi, opens, exercise, details = {}, {}, set(), [], []
    for i, ((group, item), line) in enumerate(zip(cases, raw.splitlines(), strict=True)):
        receipt = json.loads(line)
        require(canonical(receipt).encode() == line, "non-canonical receipt")
        clocks(receipt, totals, not i)
        data = receipt["data"]
        body = source(item)
        text = body.decode("utf-8-sig")
        sample = generated.get(item["sha256"], {})
        ctx = readback(body, item["path"], sample, data, verifier)
        label = labels.get(item["sha256"]) if mode == "author" else None
        details.append(audit(data, text, label))
        totals.update(details[-1]["stats"])
        totals["union_calls"] += data["calls"]
        record(data, ctx, group, item, text, verifier, label, records, multi, opens)
        for q in ctx[2].values():
            behavior.update(features(q))
        if ctx[2]:
            exercise.append(dict(id=lang + "-" + str(i), command="query", level="L2",
                                 profile="D", text=next(iter(ctx[2].values()))))
    require(exercise and opens, "missing reader probes")
    if mode == "author":
        require(sum(bool(r["probe"]) for r in details) == 5, "missing manual sample")
    metrics = {name: documents(items) for name, items in records.items()}
    differences = {name: changes(records["line/prior"], items) for name, items in records.items()}
    relative = {}
    for name, items in records.items():
        arm, aggregation = name.split("/")
        parent = {"extract": "line", "audit": "extract", "generated": "audit",
                  "reconciled": "generated"}.get(arm)
        if parent:
            other = records[parent + "/" + aggregation]
            relative[name] = dict(parent=parent, differences=changes(other, items),
                                  changed=sum(q["added"] != r["added"] or q["removed"] != r["removed"]
                                              for q, r in zip(other, items, strict=True)))
        if arm == "reconciled":
            relative[name]["vs_audit"] = changes(records["audit/" + aggregation], items)
    print(mode, lang, "checked", len(cases), "docs", totals["blocks"], "blocks", flush=True)
    return dict(rows=records, metrics=metrics, differences=differences, relative=relative,
                multi=multi, stats=totals,
                details=details, probes=agreement(details), corpus=catalog, queries=behavior,
                refs=sorted(opens)), exercise


def scoring_files():
    return {p.name: hashfile(p) for p in (ANNOTATIONS, Path(__file__), HERE / "analysis225.py")}


def verify(args, generated):
    out = args.output
    if not args.check:
        out.mkdir(parents=True, exist_ok=False)
    model = validate_e5(args.e5)
    measured, scoring = seal(args.folder, generated), scoring_files()
    labels = annotations()
    groups, queries = {}, {}
    for mode, lang in panels(generated):
        data, probes = score(args.folder, args.e5, generated, mode, lang, labels)
        groups.setdefault(mode, {})[lang] = data
        queries.setdefault(mode, []).extend(probes)
    reader = {mode: verify_reader(out, mode, group, queries[mode], args.check)
              for mode, group in groups.items()}
    require(measured == seal(args.folder, generated) and scoring == scoring_files(),
            "changed run or scorer")
    if args.generated:
        again = verified(*args.generated)
        require(generated == again and generated.stamp == again.stamp, "changed generation")
    require(model == validate_e5(args.e5), "E5 drift")
    for lang in ("zh", "en"):
        for _, item in panel(lang):
            if not generated or item["sha256"] in generated:
                source(item)
    report = dict(exercise="maintenance_only", measured=measured, scoring=scoring, groups=groups, reader=reader,
                  e5=model, generation=generated.stamp if generated else None)
    final = out / "complete.json"
    if not args.check:
        save(final, report)
    require(canonical(json.loads(final.read_bytes())) == canonical(report), "changed scores")


if __name__ == "__main__":
    verify(*arguments(__doc__, True))
