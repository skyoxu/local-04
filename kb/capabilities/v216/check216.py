"""Independent acceptance of local score artifacts. ADR-0040 and ADR-0045."""
import argparse
from collections import Counter, defaultdict
import json
from math import isclose, log
from pathlib import Path
import re

from compare216 import PAIRED, REVISION, base, combine, environment, measurements, verified_workers
from hybrid215 import BM25, LIMIT, catalog, require, terms


def confirm(folder, summary, evidence, paired):
    result = json.loads(summary.read_bytes())
    require(result["scorer"] == base.digest(Path(__file__).with_name("compare216.py")),
            "unexpected scorer")
    workers = verified_workers(folder)
    seals = {p: json.loads((folder / p / "complete.json").read_bytes()) for p in ("repeat", "measure")}
    files = {}
    for (phase, key), doc in workers.items():
        measurements(doc, result["runtime"])
        require(environment(doc) == result["runtime"] and doc["paired"] == PAIRED
                and doc["protocol"] == base.PROTOCOL, "different replay conditions")
        require(doc["bge"] == (REVISION if "-bge-" in key else None), "wrong replay model")
        require(doc["snapshot"] == result["snapshot"] and len(doc["rows"]) == 48, "wrong corpus")
        name = phase + "/" + key + ".json"
        fingerprint = seals[phase][key]["digest"]
        require(base.read(folder / name, fingerprint) == doc, "changed worker evidence")
        files[name] = fingerprint
    require(files == result["files"], "summary and worker digests differ")
    require(result == combine(folder, evidence, paired), "summaries do not match raw evidence")
    return workers


def words(text):
    tokens = []
    for part in re.findall(r"[\u3400-\u9fff]+|[a-z0-9]+", text.casefold()):
        if ord(part[0]) >= 0x3400:
            tokens.extend(part)
            tokens.extend(a+b for a, b in zip(part, part[1:]))
        else:
            tokens.append(part)
    return tokens


def derive(queries, workers, lang):
    _, ids, texts = catalog("author", lang)
    bag = [Counter(words(t)) for t in texts]
    avg = sum(sum(d.values()) for d in bag) / len(bag)
    df = Counter(t for d in bag for t in d)
    index = BM25(texts, lang)
    dense = workers["measure", "dense-" + lang]["rows"]
    hybrid = workers["measure", "hybrid-" + lang]["rows"]
    rows = []
    for i, (raw, h) in enumerate(zip(dense, hybrid, strict=True)):
        q = queries[i // 2][h["part"]]
        keys = list(dict.fromkeys(words(q)))
        scores = []
        rebuilt = Counter()
        for term in dict.fromkeys(terms(q, lang)):
            for doc, weight in index.weights.get(term, ()):
                rebuilt[doc] += weight
        for j, counts in enumerate(bag):
            norm = 1.2 * (0.25 + 0.75 * sum(counts.values()) / avg)
            value = sum(log((len(ids)+1)/(df[t]+0.5)) * counts[t] * 2.2 / (counts[t]+norm)
                        for t in keys if t in counts)
            require(isclose(value, rebuilt[j], rel_tol=1e-12), "term score drift")
            if value > 0:
                scores.append((ids[j], value))
        top = sorted(scores, key=lambda s: -s[1])[:LIMIT]
        require([k for k, _ in top] == h["lexical"], "term ranking drift")
        votes = defaultdict(float)
        for members in (raw["dense"], h["lexical"]):
            for pos, key in enumerate(members, 1):
                votes[key] += 1 / (60 + pos)
        order = sorted(votes, key=lambda k: -votes[k])[:LIMIT]
        for phase, arm in (("measure", "hybrid"), ("measure", "hybrid-bge"), ("repeat", "hybrid-bge")):
            other = workers[phase, arm + "-" + lang]["rows"][i]
            require(other["pre"] == order and other["lexical"] == h["lexical"] and
                    other["dense"] == raw["dense"], "fusion drift")
        rows.append(dict(i=h["i"], part=h["part"], bm25=top, rrf=[(k, votes[k]) for k in order]))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "evidence", "paired", "summary", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    trials = confirm(args.folder, args.summary, args.evidence, args.paired)
    queries, _, _ = base.inputs(args.evidence)
    audit = {lang: derive(queries[lang], trials, lang) for lang in ("zh", "en")}
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(audit, f, ensure_ascii=False, allow_nan=False)
        f.write("\n")
    print("Verified", len(trials), "workers and", sum(map(len, audit.values())), "fusion lists")
