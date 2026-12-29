"""Summarize verified paired experiments, including a line-only ablation. ADR-0044/0045."""
import argparse
import json
from pathlib import Path

import assess221
import contrast221
from manuscript221 import ARMS
from inputs220 import digest, rank, require, save, targets
from hybrid215 import catalog
from ranking221 import order
from progress220 import journal


def hits(rows, key):
    return [sum(0 < r[key] <= k for r in rows) for k in (3, 10, 30)]


def shift(before, after, key, limit=10, direct=True):
    """Identify losses and gains by frozen group and row, including both languages."""
    gained, lost = [], []
    for a, b in zip(before, after, strict=True):
        require(all(a[k] == b[k] for k in ("group", "i", "target", "support")), "unpaired")
        if direct and a["support"] != 1:
            continue
        left = 0 < a[key] <= limit
        right = 0 < b[key] <= limit
        if left != right:
            (lost if left else gained).append([a["group"], a["i"], a["target"], a[key], b[key]])
    return dict(gained=gained, lost=lost)


def documents(rows):
    direct = [r for r in rows if r["support"] == 1]
    partial = [r for r in rows if r["support"] == .5]
    return dict(n=len(rows), direct=len(direct), partial=len(partial),
                lines=sum(r["lines"] for r in rows), calls=sum(r["calls"] for r in rows),
                selected=sum(r["reason"] == "selected" for r in direct),
                aggregation_loss=sum(0 < r["anchor_rank"] <= 10 and not 0 < r["grounded"] <= 10
                                     for r in direct),
                aggregation_gain=sum(0 < r["grounded"] <= 10 and not 0 < r["anchor_rank"] <= 10
                                     for r in direct),
                other_only=sum(0 < r["rank"] <= 10 and not 0 < r["grounded"] <= 10 for r in direct),
                partial_grounded=hits(partial, "grounded"),
                **{k: hits(direct, k) for k in ("rank", "grounded", "anchor_rank")})


def controls(rows):
    anchors = rows["anchors"]
    direct = [r for r in anchors if r["support"] == 1]
    hard = rows["hard"]
    fields = ("present", "intrusion", "both", "clean", "clean_exact", "refused")
    return dict(direct=hits(direct, "rank"), negative=hits(anchors, "negative"),
                direct_negative=hits(direct, "negative"), hard=hits(hard, "rank"),
                wrong=hits(hard, "wrong_rank"), **{k: sum(r[k] for r in hard) for k in fields})


def comparison(stages, paired):
    old, new = paired["baseline"], paired["quota"]
    shifts = {}
    for k in (3, 10, 30):
        for field in ("rank", "negative", "direct_negative"):
            key = "rank" if field == "rank" else "negative"
            shifts[field + str(k)] = shift(old["anchors"], new["anchors"], key, k,
                                           direct=field != "negative")
    docs = {}
    for step, rows in stages.items():
        if step in ("chapter", "line_evidence"):
            before = stages["line"]
        elif step == "quota":
            before = stages["evidence"]
        else:
            before = stages["chapter"] if step == "evidence" else rows
        docs[step] = dict(**documents(rows), delta=shift(before, rows, "grounded"),
                          gdd=documents([r for r in rows if r["kind"] == "gdd"]))
    return dict(docs=docs, old=controls(old), new=controls(new), moves=shifts,
                replaced=sum(len(r["added"]) for r in paired["changes"]))


def missed_context(docs, pairs, lang, manuscripts, controls):
    """Inspect existing evidence only. Nearby rows never substitute for the anchor."""
    view, ids, _ = catalog("author", lang)
    support = targets(view, ids)
    raw = (docs / ("author-" + lang + ".jsonl")).read_bytes()
    anchors = (pairs / (lang + ".jsonl")).read_bytes()
    require(digest(raw) == manuscripts["output"] and digest(anchors) == controls["output"],
            "changed context traces")
    queries = anchors.splitlines()[:120:2]
    cases = controls["arms"]["adaptive"]["baseline"]["anchors"]
    source = manuscripts["results"]["adaptive"]["line"]
    result = []
    for original, data, case, marked in zip(queries, raw.splitlines(), cases, source, strict=True):
        require(all(case[key] == marked[key] for key in ("group", "i", "target", "support")),
                "document and control mismatch")
        if case["support"] != 1 or case["rank"]:
            continue
        line = marked["line"]
        accepted = support[case["target"]]
        row = json.loads(original)["row"]
        parts = row["routes"]
        stage = ("refused" if not parts else
                 "merge" if any(rank(p["final"], accepted) for p in parts) else
                 "fusion" if any(rank(p[k], accepted) for p in parts for k in ("dense", "lexical"))
                 else "cutoff")
        nearby = []
        for key, record in json.loads(data)["records"].items():
            distance = int(key) - line
            if 0 < abs(distance) <= 3:
                nearby.append(dict(distance=distance, rank=rank(order(record, "adaptive", False), accepted)))
        result.append(dict(group=case["group"], i=case["i"], target=case["target"], stage=stage,
                           line=line, nearby=nearby, elsewhere=marked["rank"]))
    return result


def report(docs, pairs, model, output, emit):
    own = digest(Path(__file__).read_bytes())
    emit("checking_controls")
    seen = {}
    controls_data = contrast221.run_all(pairs, model, False, seen=seen)
    emit("checking_manuscripts")
    documents_data = assess221.run_all(docs, model, False, seen=seen)
    result = {}
    for lang in ("zh", "en"):
        emit("comparison", lang=lang)
        data = documents_data["results"]["author"][lang]
        controls_lang = controls_data["results"][lang]
        result[lang] = {"pool_misses": missed_context(docs, pairs, lang, data, controls_lang)}
        for arm in ARMS:
            stages = data["results"][arm]
            paired = controls_data["results"][lang]["arms"][arm]
            result[lang][arm] = comparison(stages, paired)
    require(own == digest(Path(__file__).read_bytes()), "comparison changed")
    save(output, dict(script=own, controls=controls_data["sources"], documents=documents_data["sources"],
                      results=result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("documents", type=Path)
    parser.add_argument("controls", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with journal(args.output.with_suffix(".progress")) as log:
        report(args.documents, args.controls, args.model, args.output, log)
