"""Replay original GDI labels and a separately reviewed evidence slice. ADR-0056."""
import argparse
from collections import Counter
from pathlib import Path

import transfer
from semantic_replay import digest, fingerprint, latest, parse, predict, replay, require, save, semantic

AUDIT = "f42d2a0e68eb767759450455fe35c26927df75c887007f915a8c0eceb1ea4d5b"
READER = "a01232dfa9ce46b59972f024a9beec0e695a9b391e7685e4178078886d522299"


def readers():
    blob = (replay.HERE/"semantic-reader.json").read_bytes()
    require(digest(blob) == READER, "reader manifest changed")
    new = semantic()
    require(fingerprint(new) == parse(blob), "reader drift")
    return latest(), new


def checked(cases):
    raw = (replay.HERE/"gdi-review.json").read_bytes()
    require(digest(raw) == AUDIT, "review drift")
    rows = parse(raw)
    require(len(rows) == len(cases) == 152, "missing inputs")
    for row, (text, truth) in zip(rows, cases):
        require(row["id"] == digest(text.encode()), "wrong input")
        for dim in ("guides", "loops"):
            require(set(truth[dim]) == set(row[dim]), "dropped link")
            for tag in row[dim].values():
                require(tag["status"] in ("supported", "conflict", "insufficient"), "bad review")
                if tag["status"] != "insufficient":
                    a, b = tag["span"]
                    require(0 <= a < b <= len(text), "invalid evidence")
    return rows


def evaluate(source):
    editions = readers()
    cases, population = transfer.load(source, editions[0]["guides"].keys())
    tags = checked(cases)
    result = dict(review=AUDIT, reader=READER, population=population, versions={})
    for data in editions:
        outputs = predict(data, [text for text, _ in cases])
        rows, misses = [], Counter()
        for (_, labels), output, row in zip(cases, outputs, tags):
            supported = {dim: [key for key, tag in row[dim].items()
                               if tag["status"] == "supported" and not tag.get("scope")]
                         for dim in ("guides", "loops")}
            for key in supported["loops"]:
                if key not in output["loops"]:
                    misses["not_ranked" if key in output["related"] else "not_retrieved"] += 1
            rows.append(dict(id=row["id"], guides=output["guides"], loops=output["loops"],
                             original=transfer.score(output, labels),
                             evidenced=transfer.score(output, supported)))
        result["versions"][data["inference_version"]] = dict(
            rows=rows, missed_supported_links=dict(misses),
            original=replay.totals([r["original"] for r in rows]),
            evidenced=replay.totals([r["evidenced"] for r in rows]))
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument("--source", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    result = evaluate(args.source.read_bytes())
    save(args.output, result)
    for version, row in result["versions"].items():
        print(version, row["original"], row["evidenced"])
