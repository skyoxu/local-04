"""Rebuild ranks from four measured arms and the pinned local originals (ADR-0040/0045)."""
from pathlib import Path
from collections import defaultdict
import json
import sys
import math

from measure217 import HERE, ARMS, PIN, digest, manifest, queries, require, latency, base
from hybrid215 import catalog, BM25
from protected217 import select
from trial217 import checked_receipts
from measure217 import START, sources

ARCHIVE = {
    "zh": "53fe79b361b706adb878a40db25cf9de692ad70a7ff0fccc27f7537b65f6f703",
    "en": "9bf9024f46f0251879567c406c80335b5a2ad756eacafb144d0cc2833cdc411d",
}


def validate_timing(result):
    def valid(x):
        return type(x) in (float, int) and math.isfinite(x)
    require(valid(result["peak"]) and result["peak"] > 0, "invalid peak")
    points = [result["setup"], result["warmup"]] + [row["timing"] for row in result["rows"]]
    for point in points:
        wall, cpu = point["wall_ms"], point["cpu_ms"]
        require(valid(wall) and wall > 0 and valid(cpu) and cpu >= 0, "invalid timing")
    require(result["latency"] == latency(result["rows"][::2]), "timing drift")


def checked(source, lang, arm, ids, view, lex):
    path = source / (arm + "-" + lang + ".json")
    raw = path.read_bytes()
    result = json.loads(raw)
    require(result["arm"] == arm and result["lang"] == lang and result["panel"] == PIN,
            "wrong result identity")
    require(result["index"] == manifest()["index"][lang] and
            result["engine"] == digest((HERE / "protected217.py").read_bytes()), "index or code drift")
    refs = {view["nodes"][ref]["id"]: ref for ref in view["definitions_zh"]}
    index = {doc: pos for pos, doc in enumerate(ids)}
    visible = base.visible_body()
    validate_timing(result)
    require(result["sources"] == START, "unverified implementation")
    for row, (grp, i, key, q) in zip(result["rows"], queries(lang), strict=True):
        require((grp, i, key) == (row["group"], row["i"], row["key"]), "query order changed")
        require((row["mode"], row["lang"], row["arm"]) == ("author", lang, arm), "scope mismatch")
        require(row["catalog_version"] == view["catalog_version"] and
                row["snapshot"] == view["snapshot_id"], "snapshot mismatch")
        require(row["visible"] == bool(list(visible(q))), "visibility drift")
        dense = [index[k] for k in row["dense"]]
        sim = row["similarities"]
        require(len(sim) == 30 and all(type(x) is float and math.isfinite(x) for x in sim)
                and sim == sorted(sim, reverse=True), "invalid similarities")
        ranks = [] if arm == "dense" else lex.rank(q)
        require([ids[n] for n in ranks] == row["lexical"], "lexical drift")
        final = [ids[n] for n in select(dense, ranks, arm)]
        require(row["final"] == final and row["picks"] == final[:10] and
                row["refs"] == [refs[item] for item in final], "results changed")
    return result, digest(raw)


def stats(rows, field, value):
    cases = [item for item in rows if item["support"] == value]
    ranks = [item[field] for item in cases]
    rr = sum(1 / n for n in ranks if 0 < n <= 10)
    return dict(n=len(ranks), top=[sum(0 < n <= k for n in ranks) for k in (1, 3, 10, 30)],
                mrr10=round(rr / len(ranks), 4) if ranks else None)


def summarize(rows):
    return dict(total=len(rows), unlocated=sum(r["support"] == 0 for r in rows),
                content=round(100 * sum(r["support"] for r in rows) / len(rows), 1),
                direct=stats(rows, "rank", 1), partial=stats(rows, "rank", .5),
                control=stats(rows, "negative", 1), partial_control=stats(rows, "negative", .5),
                visible=sum(r["visible"] for r in rows),
                visible_control=sum(r["control_visible"] for r in rows),
                visible_direct10=sum(r["visible"] and r["support"] == 1 and 0 < r["rank"] <= 10
                                     for r in rows))


def evaluate(folder, lang):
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
    arms = {}
    for arm in ARMS:
        result, checksum = checked(folder, lang, arm, ids, view, lex)
        dense = [(row["dense"], row["similarities"]) for row in result["rows"]]
        if arm == "dense":
            reference = dense
        require(digest(json.dumps(dense[:48]).encode()) == ARCHIVE[lang], "archive drift")
        require(dense == reference, "different dense inputs")
        output = dict(sha256=checksum, latency=result["latency"], peak=result["peak"], groups={})
        rows = iter(result["rows"])
        for name in ("prior", "native", "new"):
            cases = []
            for item in panel["groups"][name]:
                if item["lang"] != lang:
                    continue
                a, b = next(rows), next(rows)
                target = item["target"]
                def first(row):
                    return next((n for n, key in enumerate(row["final"], 1) if key in supported[target]), 0)
                cases.append(dict(i=item["i"], target=target, support=item["support"], rank=first(a),
                                  negative=first(b), visible=a["visible"], control_visible=b["visible"]))
            output["groups"][name] = dict(rows=cases, **summarize(cases))
        arms[arm] = output
    return arms


def report(folder):
    stamps = checked_receipts(folder)
    result = {lang: evaluate(folder, lang) for lang in ("zh", "en")}
    require(sources() == START and all(stamps[arm + "-" + lang] == result[lang][arm]["sha256"]
                                       for arm in ARMS for lang in result), "measurement changed")
    result["combined"] = {arm: {name: summarize([r for lang in ("zh", "en")
                          for r in result[lang][arm]["groups"][name]["rows"]])
                          for name in ("prior", "native", "new")} for arm in ARMS}
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Supply one measured folder")
    print(json.dumps(report(Path(sys.argv[1])), indent=1, allow_nan=False))
