"""Author-only derivations after the isolated release. ADR-0045."""
from collections import defaultdict
from build25 import HERE, OLD, OUT, build, check, define, digest, excerpt, load, store, table
from check25 import verify


def extend(view, files, ids, changes):
    check(view["mode"] == "author" and "a2z" in view["sources"])
    for record in table("creative"):
        origin = ids["play." + record[1]]
        key, = view["nodes"][origin]["parents"]
        check(view["documents"][key]["source"] == "a2z")
        pointer, quote = excerpt(files, view["documents"][key], record[2])
        define(view, ids, changes, record, origin, pointer, quote)


def check_plays():
    from build25 import parent
    _, view, files = parent("author")
    details = defaultdict(list)
    for edge in view["edges"]:
        if edge["kind"] == "detail":
            details[edge["from"]].append(edge["to"])
    findings = {}
    notes = dict(table("plays"))
    check(len(notes) == len(table("plays")) == 104)
    for ref, node in view["nodes"].items():
        if not ref.startswith("play."):
            continue
        key, = node["parents"]
        doc = view["documents"][key]
        check(doc["source"] == "a2z" and details[ref])
        evidence = []
        for child in [ref, *details[ref]]:
            row = view["nodes"][child]
            check(row["parents"] == [key])
            pointer, text = excerpt(files, doc, row["pointer"].replace("L", ""))
            check(text.strip() == row["quote"].strip())
            evidence.append(dict(ref=child, pointer=pointer, behavior=row["summary"]))
        findings[ref] = dict(review=notes[ref], evidence=evidence, source=doc)
    check(set(findings) == set(notes))
    return findings


def seal():
    folder = OUT / "evaluation"
    pin = load(HERE / "evaluation.json")
    check(pin == load(folder / "receipt.json") and digest((folder / "bundle.zip").read_bytes()) == pin["zip_sha256"])
    for name, value in load(HERE / "evaluation.verified.json")["sha256"].items():
        check(value == digest((folder / name).read_bytes()))
    return pin


if __name__ == "__main__":
    first = seal()
    findings = check_plays()
    build("author", extend)
    verify("author", extend)
    check(first == seal())
    store(OUT / "author" / "plays.json", findings)
    store(HERE / "receipts.json", [load(HERE / "author.json"), first])
    print("Author source review", len(findings), digest((OUT / "author" / "plays.json").read_bytes()))
