"""Held-out task designs. Labels come from a separate description. ADR-0056."""
import argparse
import gzip
from io import BytesIO
from pathlib import Path
import re
from zipfile import ZipFile

from gdi_audit import readers, transfer
from semantic_replay import digest, parse, predict, replay, require, save

PIN = "176e7141089cda09aee060c51f2ec2242e5d2514fc70c38a772cf5946700035c"


def population(source, reference):
    blob = (replay.HERE/"design-holdout.json").read_bytes()
    require(digest(blob) == PIN, "holdout protocol changed")
    protocol = parse(blob)
    require(digest(source) == protocol["archive_sha256"], "design source drift")
    inputs = dict(brief=[], full=[])
    seen = {transfer.normalize(text) for text in reference}
    with ZipFile(BytesIO(source)) as archive:
        paths = sorted(n for n in archive.namelist() if n.endswith("/task.yaml") and
                       "/atom_" not in n)
        labels = protocol["labels"]
        require(len(paths) == len(labels) == 51, "missing design documents")
        for path, label in zip(paths, labels):
            doc = archive.read(path.replace("task.yaml", "game/README.md"))
            require(digest(doc) == label["input"] and digest(archive.read(path)) == label["source"],
                    "wrong description or design")
            full = re.sub(r"(?m)^# .*$", "", doc.decode("utf-8-sig")).strip()
            brief = re.split(r"(?m)^## ", full, maxsplit=1)[0].strip()
            for name, text in (("brief", brief), ("full", full)):
                key = transfer.normalize(text)
                require(key and key not in seen, "empty or overlapping input")
                seen.add(key)
                inputs[name].append(text)
    return inputs, labels


def assess(editions, texts, labels):
    result = {}
    for data in editions:
        answers = predict(data, texts)
        rows = []
        for text, label, answer in zip(texts, labels, answers):
            rows.append(dict(id=digest(text.encode()), scores=transfer.score(answer, label),
                             loops=answer["loops"], guides=answer["guides"],
                             status=answer["status"]))
        result[data["inference_version"]] = dict(
            totals=replay.totals([r["scores"] for r in rows]), rows=rows)
    return result


def evaluate(source, gdi):
    editions = readers()
    raw = (replay.HERE/"gdds.json.gz").read_bytes()
    require(digest(raw) == replay.TEXTS, "prior corpus drift")
    cases, _ = transfer.load(gdi, editions[0]["guides"].keys())
    inputs, labels = population(source, parse(gzip.decompress(raw)) + [t for t, _ in cases])
    return dict(protocol=PIN, results={name: assess(editions, texts, labels)
                                       for name, texts in inputs.items()})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument("--source", required=True, type=Path)
    cli.add_argument("--gdi", required=True, type=Path)
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    require(not args.output.exists(), "output already exists")
    report = evaluate(args.source.read_bytes(), args.gdi.read_bytes())
    save(args.output, report)
    for name, result in report["results"].items():
        for version, values in result.items():
            print(name, version, values["totals"])
