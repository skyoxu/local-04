"""Replay the preregistered four treatments without passing labels to search."""
import argparse
import json
import math
from pathlib import Path

from benchmark216 import PAIRED, REVISION, base, identity, latency, require
from hybrid215 import BM25, LIMIT, catalog, fuse
from rerank216 import ARMS, reorder
from trial216 import replay, verified_workers


def environment(report):
    hardware = {k: report[k] for k in ("platform", "python", "cpu", "cpu_count", "threads")}
    require(all(hardware.values()) and report["tokenizer_parallelism"] == "false", "invalid runtime")
    hardware["tokenizer_parallelism"] = "false"
    return hardware


def measurements(report, expected):
    require(environment(report) == expected, "different timing environments")

    def positive(v, lower):
        return type(v) in (int, float) and math.isfinite(v) and v >= lower

    require(positive(report["peak_mib"], 0.1), "bad peak memory")
    phases = [report[k] for k in ("index", "reranker", "warmup")]
    for point in phases + [row["timing"] for row in report["rows"]]:
        require(all(positive(point[k], 0) for k in ("wall_ms", "cpu_ms")), "bad duration")
    require(report["index"]["wall_ms"] > 0 and report["warmup"]["wall_ms"] > 0 and
            (not report["bge"] or report["reranker"]["wall_ms"] > 0), "missing measurement")
    require(all(r["timing"]["wall_ms"] > 0 for r in report["rows"]), "missing query duration")
    require(report["latency"] == latency(report["rows"]), "timing drift")


def checked(report, arm, lang, prior, queries, texts, ids, blocks, reference, view):
    require((report["arm"], report["lang"], report["protocol"], report["paired"]) ==
            (arm, lang, base.PROTOCOL, PAIRED), "wrong experiment")
    require(report["sources"] == identity() and report["threads"] == 3, "wrong code or runtime")
    group = prior["groups"]["summary"][lang]
    with_bge = arm.endswith("-bge")
    require(report["bge"] == (REVISION if with_bge else None), "wrong model")
    require((report["snapshot"], report["index_hash"]) ==
            (prior["snapshot"], group["index_hash"]), "wrong data")
    lexical = BM25(texts, lang) if arm.startswith("hybrid") else None
    expected = [(q, part) for q in queries for part in ("natural", "control")]
    rows = report["rows"]
    for n, (row, (q, part), before) in enumerate(zip(rows, expected, group["rows"], strict=True)):
        require((row["mode"], row["snapshot"], row["lang"], row["i"], row["source"], row["part"]) ==
                ("author", prior["snapshot"], lang, q["i"], q["source"], part), "wrong row")
        require(row["visible"] == before["visible"] == bool(list(blocks(q[part]))), "visibility drift")
        dense = row["dense"]
        require(len(dense) == len(set(dense)) == LIMIT and set(dense) <= set(ids), "bad dense list")
        require(dense[:10] == before["picks"] and dense == reference[n]["dense"], "baseline drift")
        scores = row["similarities"]
        require(len(scores) == LIMIT and all(math.isfinite(s) for s in scores)
                and scores == sorted(scores, reverse=True) and scores == reference[n]["similarities"]
                and math.isclose(scores[0], before["best"], rel_tol=0, abs_tol=1e-6), "E5 score drift")
        votes = [ids[i] for i in lexical.rank(q[part])] if lexical else []
        pre = fuse(dense, votes)
        require(row["lexical"] == votes and row["pre"] == pre, "recall drift")
        require((row["logits"] is not None) == with_bge, "wrong rerank arm")
        final = reorder(pre, row["logits"]) if with_bge else pre
        require(row["final"] == final and row["picks"] == final[:10], "rerank drift")
        require(row["catalog_version"] == view["catalog_version"] and
                all(k in view["definitions_zh"] and view["nodes"][k]["id"] == doc
                    for k, doc in zip(row["refs"], final, strict=True)), "version drift")
    return rows


def judge(view, ids, rows, labels):
    require(not any({"rank", "available", "control", "before"} & row.keys() for row in rows),
            "unexpected labels in raw results")
    base.judge(view, ids, rows, labels)
    full = [dict(r, picks=r["pre"]) for r in rows]
    control = [dict(r, part="natural") for r in rows if r["part"] == "control"]
    base.judge(view, ids, full, labels)
    base.judge(view, ids, control, labels)
    controls = {r["i"]: r["rank"] for r in control if "rank" in r}
    for row, pre in zip(rows, full, strict=True):
        if "rank" in row:
            row.update(before=pre["rank"], control=controls[row["i"]])


def summary(rows, source=None):
    stats = base.score(rows, source)
    direct = [r for r in rows if "rank" in r and (source is None or r["source"] == source)]
    stats.update(pre30=sum(bool(r["before"]) for r in direct),
                 mrr10=round(sum(1/r["rank"] for r in direct if r["rank"])/len(direct), 4),
                 control_top=[sum(0 < r["control"] <= k for r in direct) for k in (1, 3, 10)])
    return stats


def combine(folder, evidence, paired):
    queries, labels, _ = base.inputs(evidence)
    prior = base.read(paired, PAIRED)
    blocks = base.visible_body()
    workers = verified_workers(folder)
    result = dict(content={}, groups={}, files={}, protocol=base.PROTOCOL, paired=PAIRED,
                  mode="author", snapshot=prior["snapshot"],
                  sources=identity(), scorer=base.digest(Path(__file__)))
    for group in ("all", "zh", "en"):
        sub = [r for r in labels if group == "all" or r["lang"] == group]
        result["content"][group] = round(100 * sum(r["support"] for r in sub)/len(sub), 1)
    require(result["content"] == prior["content"], "content drift")
    for lang in ("zh", "en"):
        view, ids, texts = catalog("author", lang)
        require(view["snapshot_id"] == prior["snapshot"], "wrong snapshot")
        result["catalog_version"] = view["catalog_version"]
        groups = result["groups"][lang] = {}
        reference = None
        for arm in ARMS:
            key = arm + "-" + lang
            report = workers["measure", key]
            if arm.endswith("-bge"):
                replay(report["rows"], workers["repeat", key]["rows"])
            for phase in ("measure", "repeat"):
                if (phase, key) in workers:
                    path = folder / phase / (key + ".json")
                    result["files"][phase + "/" + path.name] = base.digest(path)
            measurements(report, result.setdefault("runtime", environment(report)))
            if arm == "dense":
                reference = report["rows"]
            rows = checked(report, arm, lang, prior, queries[lang], texts, ids, blocks, reference, view)
            judge(view, ids, rows, labels)
            if arm == "dense":
                require(base.score(rows) == prior["groups"]["summary"][lang]["totals"]["all"],
                        "baseline not reproduced")
            data = {k: report[k] for k in ("peak_mib", "index", "reranker", "warmup", "latency")}
            data["natural"] = latency([r for r in rows if r["part"] == "natural"])
            data["all"] = summary(rows)
            data["native"] = summary(rows, lang)
            data["translated"] = summary(rows, "zh" if lang == "en" else "en")
            data["ranks"] = [[r[k] for k in ("i", "before", "rank", "control")] for r in rows if "rank" in r]
            groups[arm] = data
            print(lang, arm, data["all"], data["native"]["top"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "evidence", "paired", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    result = combine(args.folder, args.evidence, args.paired)
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, ensure_ascii=False, allow_nan=False, indent=1)
        handle.write("\n")
