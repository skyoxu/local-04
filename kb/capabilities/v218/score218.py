"""Replay observed lexical ranks, spans, fusion and evidence. ADR-0040, ADR-0044/45."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

from measure218 import HERE, latency, START, sources, GROUPS, ARMS, digest, manifest, queries, require
from trial218 import checked_receipts
from context218 import plan, merge
from hybrid215 import catalog, BM25
from protected217 import select
from score217 import summarize, validate_timing


def replay(row, q, lang, arm, ids, refs, lex, index, seen):
    reason, spans = plan(q, lang, arm)
    require(row["reason"] == reason, "gate mismatch")
    for (kind, a, b), part in zip(spans, row["routes"], strict=True):
        require((kind, a, b) == (part["kind"], part["start"], part["end"]), "wrong span")
        text = q[a:b]
        dense = [index[k] for k in part["dense"]]
        sim = part["similarities"]
        require(len(sim) == 30 and all(type(x) is float and math.isfinite(x) and abs(x) <= 1.00001 for x in sim)
                and sim == sorted(sim, reverse=True), "invalid similarities")
        value = (dense, sim)
        require(seen.setdefault(text, value) == value, "inconsistent dense input")
        ranks = lex.rank(text)
        require([ids[i] for i in ranks] == part["lexical"], "lexical drift")
        require([ids[i] for i in select(dense, ranks, "protected")] == part["final"],
                "route changed")
    final = merge(row["routes"])
    require(row["final"] == final and row["picks"] == final[:10] and
            row["refs"] == [refs[item] for item in final], "evidence changed")


ARCHIVE = {
    "zh": "41f4760c58adcef74e417e0a662890c92a35a05c3daee16ff0bb28567a1f6399",
    "en": "b59395e166d07982f5699b8aa164e86f97cb23d231e5cd63bd8048b994b796a1",
}


def check_archive(lang, rows):
    original = [[r["routes"][0][k] for k in ("dense", "similarities", "lexical", "final")]
                for r in rows[:72]]
    require(digest(json.dumps(original).encode()) == ARCHIVE[lang], "v2.17 archive drift")


def checked(folder, tag, stamp, lang, arm, view, ids, lex, seen):
    raw = (folder / (tag + ".json")).read_bytes()
    require(digest(raw) == stamp, "worker changed after exit")
    result = json.loads(raw)
    require(result["index"] == manifest()["index"][lang], "index drift")
    validate_timing(result)
    if arm == "baseline":
        check_archive(lang, result["rows"])
    refs = {view["nodes"][ref]["id"]: ref for ref in view["definitions_zh"]}
    index = {doc: pos for pos, doc in enumerate(ids)}
    for row, (grp, i, key, q, offset) in zip(result["rows"], queries(lang), strict=True):
        require((grp, i, key, offset) == (row["group"], row["i"], row["key"], row["offset"]),
                "query order changed")
        require((row["mode"], row["lang"], row["arm"]) == ("author", lang, arm), "scope mismatch")
        require(row["snapshot"] == view["snapshot_id"] and
                row["catalog_version"] == view["catalog_version"], "snapshot mismatch")
        replay(row, q, lang, arm, ids, refs, lex, index, seen)
    return result


def metrics(rows):
    stats = summarize(rows)
    stats["refused"] = stats["total"] - stats.pop("visible")
    stats["refused_control"] = stats["total"] - stats.pop("visible_control")
    stats.pop("visible_direct10")
    stats["refused_direct"] = sum(r["support"] == 1 and not r["visible"] for r in rows)
    return stats


def grade(rows, lang, supported):
    pairs = iter(rows)
    cases = []
    for group, items in ((g, manifest()["groups"][g]) for g in GROUPS):
        for item in items:
            if item["lang"] != lang:
                continue
            a, b = next(pairs), next(pairs)
            target = item["target"]
            require(item["support"] != 1 or supported[target], "unsupported label")

            def first(row):
                return next((n for n, key in enumerate(row["final"], 1) if key in supported[target]), 0)

            cases.append(dict(group=group, i=item["i"], target=target, support=item["support"],
                              rank=first(a), negative=first(b), visible=not a["reason"],
                              control_visible=not b["reason"]))
    return cases


def groups(rows):
    return {name: metrics([r for r in rows if r["group"] in names])
            for name, names in [*((g, (g,)) for g in GROUPS), ("fixed", GROUPS[:3]),
                                ("total", GROUPS)]}


CONTROLS = "3f84f3cd674f139a20ea16264589e272cbd29e440800071946f27e7b68875de6"


def diagnostics(report, controls):
    """Return per-cohort timings and same-target intrusions by control type."""
    output = {}
    for name, groupset in (("fixed", GROUPS[:3]), ("blind", GROUPS[3:])):
        positives, negatives = [], []
        classified = defaultdict(list)
        for row in report["rows"]:
            if row["group"] not in groupset:
                continue
            if row["key"] == "line":
                positives.append(row)
                continue
            negatives.append(row)
            key = row["group"], row["i"]
            kind, case = controls[key]
            classified[kind].append(case)
        data = {label: dict(total=len(rows), refused=sum(not r["control_visible"] for r in rows),
                            direct=summarize(rows)["control"]) for label, rows in classified.items()}
        output[name] = dict(positive=latency(positives), negative=latency(negatives), controls=data)
    return output


def kinds(lang, cases):
    raw = (HERE / "controls.json").read_bytes()
    require(digest(raw) == CONTROLS, "control categories changed")
    labels = {(r["group"], r["i"]): r["kind"] for r in json.loads(raw) if r["lang"] == lang}
    require(len(labels) == len(cases) == 48, "invalid control count")
    return {(r["group"], r["i"]): (labels[r["group"], r["i"]], r) for r in cases}


def evaluate(folder, stamps, lang):
    view, ids, texts = catalog("author", lang)
    panel = manifest()
    require(digest(json.dumps((ids, texts)).encode()) == panel["index"][lang] and
            view["snapshot_id"] == panel["snapshot"], "catalog drift")
    lex = BM25(texts, lang)
    supported = defaultdict(set)
    for doc in ids:
        supported[doc].add(doc)
    for edge in view["edges"]:
        src, dst = [view["nodes"][edge[k]] for k in ("from", "to")]
        if edge["kind"] == "supports" and src["id"] in ids and dst["level"] == "L1":
            supported[dst["id"]].add(src["id"])
    arms, seen = {}, {}
    for arm in ARMS:
        tag = arm + "-" + lang
        result = checked(folder, tag, stamps[tag], lang, arm, view, ids, lex, seen)
        rows = grade(result["rows"], lang, supported)
        arms[arm] = dict(sha256=stamps[tag], latency=result["latency"], peak=result["peak"],
                         groups=groups(rows), rows=rows,
                         detail=diagnostics(result, kinds(lang, rows)))
    return arms


def report(folder):
    stamps = checked_receipts(folder)
    result = {lang: evaluate(folder, stamps, lang) for lang in ("zh", "en")}
    require(sources() == START and checked_receipts(folder) == stamps, "measurement changed")
    result["combined"] = {arm: groups(result["zh"][arm]["rows"] + result["en"][arm]["rows"])
                          for arm in ARMS}
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Supply one measured folder")
    print(json.dumps(report(Path(sys.argv[1])), indent=1, allow_nan=False))
