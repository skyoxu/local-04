"""Exhaustive L2 cross-cohort comparison. ADR-0040/0042/0045/0067."""

import csv
import json
import math
import re
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from kb.capabilities.l2r1 import catalog, build


def normalize(value):
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", value.casefold())


STOP = set("and the to or where than through while not which can off all use across gameplay system "
           "mechanic into with are one for after each that them from how more during player players game "
           "they has this changes its over when may against before such between their other only will "
           "without based using state new changing many whether but rather".split())


def tokens(value):
    return [re.sub(r"(?:ing|es|s)$", "", t) for t in re.findall(r"[a-z0-9]+", value.lower())
            if len(t) > 2 and t not in STOP]


def vectorize(nodes):
    vectors = {}
    for i, row in nodes.items():
        vec = Counter(tokens(row["summary"]) + tokens(row["title"]) * 3)
        vec.update(tokens(" ".join(row["aliases"])))
        vectors[i] = vec
    freq = Counter(token for vec in vectors.values() for token in vec)
    for vec in vectors.values():
        for token, weight in vec.items():
            vec[token] = (1 + math.log(weight)) * math.log((len(nodes) + 1) / (1 + freq[token]))
        norm = math.sqrt(sum(w * w for w in vec.values()))
        for token in vec:
            vec[token] /= norm or 1
    return vectors


def grams(text):
    chars = normalize(text)
    return set(zip(chars, chars[1:]))


def dice(a, b):
    return 2 * len(a & b) / max(1, len(a) + len(b))


def score(nodes, refs, graph):
    links = catalog.capabilities(graph)
    vectors = vectorize(nodes)
    zh = {i: graph["zh"][ref] for i, ref in refs.items()}
    terms = {i: {normalize(a) for a in [r["title"], *r["aliases"], *r["translations"],
                                        zh[i]["title"], *zh[i].get("aliases", [])]} - {""}
             for i, r in nodes.items()}
    chinese = {i: (grams(r["title"]), grams(r["summary"])) for i, r in zh.items()}
    scores = {}
    for i in range(516, len(nodes) + 1):
        for j in range(1, 516):
            en = sum(w * vectors[j].get(t, 0) for t, w in vectors[i].items())
            cn = max(dice(a, b) for a, b in zip(chinese[i], chinese[j]))
            common = links[refs[i]] & links[refs[j]]
            shared = terms[i] & terms[j]
            total = max(en, cn) + .12 * bool(common) + .18 * bool(shared)
            scores[i, j] = (round(total, 6), round(en, 6), round(cn, 6),
                            " ".join(sorted(common)), " ".join(sorted(shared)))
    return scores


def cohort():
    baseline, pin = build.base("v2.10", "author")
    revision, graph, _ = catalog.load("v2.14", "author", "r2")
    db = graph["nodes"]
    old = sorted(k for k in baseline["nodes"] if k.startswith("definition."))
    index = {r["id"]: k for k, r in db.items() if k.startswith("definition.")}
    prior = [index[baseline["nodes"][k]["id"]] for k in old]
    for source, ref in zip(old, prior):
        for key in ("title", "summary"):
            if baseline["nodes"][source][key] != db[ref][key]:
                raise ValueError(source)
    added = sorted(set(index.values()) - set(prior))
    if len(set(prior)) != 515 or not all(k.startswith("definition.m:") for k in added):
        raise ValueError("Unexpected cohort")
    refs = dict(enumerate(prior + added, 1))
    return refs, graph, revision, pin["zip_sha256"]


def review(path, scores):
    decisions = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        i, label, j, note = line.split("|")
        pair = int(i), int(j)
        if pair in decisions or pair not in scores or label not in {"N", "B", "D", "X"} or not note:
            raise ValueError(line)
        decisions[pair] = label, note
    if {i for i, _ in decisions} != {i for i, _ in scores}:
        raise ValueError("Not every added definition has been reviewed")
    return decisions


def compare(output):
    refs, graph, revision, digest = cohort()
    nodes = {i: graph["nodes"][k] for i, k in refs.items()}
    zh = graph["zh"]
    scores = score(nodes, refs, graph)
    path = output / "decisions.psv"
    choices = review(path, scores)
    ranked = {i: sorted(range(1, 516), key=lambda j: scores[i, j][:2], reverse=True)
              for i in range(516, len(refs) + 1)}
    selected = {(i, j) for i, indices in ranked.items() for j in indices[:3]}
    selected.update(p for p, (_, en, cn, common, same) in scores.items()
                    if en >= .45 or cn >= .28 or common or same)
    selected.update(choices)
    headers = ["added_id", "old_id", "relation", "added_ref", "old_ref", "rank_score",
               "en_cosine", "zh_dice", "common_l1", "matching_names"]
    with (output / "pairs.csv").open("w", encoding="utf-8-sig", newline="") as all_pairs, (
            output / "review.csv").open("w", encoding="utf-8-sig", newline="") as checked:
        full, short = csv.writer(all_pairs), csv.writer(checked)
        full.writerow(headers)
        short.writerow(headers + ["added_zh", "old_zh", "added_en", "old_en", "added_behavior",
                                   "old_behavior", "added_original", "old_original", "reason"])
        for i, indices in ranked.items():
            for j in indices:
                label, note = choices.get((i, j), ("S" if (i, j) in selected else "U", ""))
                row = [i, j, label, refs[i], refs[j], *scores[i, j]]
                full.writerow(row)
                if (i, j) in selected:
                    short.writerow(row + [zh[refs[i]]["title"], zh[refs[j]]["title"],
                                          nodes[i]["title"], nodes[j]["title"],
                                          zh[refs[i]]["summary"], zh[refs[j]]["summary"],
                                          nodes[i]["summary"], nodes[j]["summary"], note])
    metrics = dict(revision=revision, old_bundle_sha256=digest, pairs=len(scores),
                   added=len(ranked), reference=515, screened_in=len(selected),
                   decisions=len(choices), decisions_sha256=sha256(path.read_bytes()).hexdigest())
    for label in ("D", "N", "B", "X"):
        pairs = [p for p, (value, _) in choices.items() if value == label]
        metrics[label] = dict(pairs=len(pairs), added=len({i for i, _ in pairs}),
                              reference=len({j for _, j in pairs}))
    (output / "counts.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    return metrics


if __name__ == "__main__":
    print(compare(Path(sys.argv[1])))
