"""Isolated paired release gate with frozen labels. ADR-0043/0044/0045."""
import sys
from pathlib import Path

from build210 import HERE, output_directory, canonical, check, digest, parent, parse, trusted, verified
from check29 import (Examples, behavior, cases, labels, paraphrases, phrases, query, rejects,
                     run, scenarios, short_suite, target)
from check28 import assess, project
from build29 import parent as prior28
from models210 import exercise


FIXED = {"holdout1", "holdout2", "holdout9", "holdout16", "holdout37", "holdout47", "cancel-natural"}


def compare(rows, before, after):
    count = len(rows)
    both = {which: [project(i) for i in answers[:count]]
            for which, answers in (("v23", before), ("v24", after))}
    old = assess(rows, dict(both, v24=both["v23"]))
    result = assess(rows, both)
    check(len(old["issues"]) == len(FIXED) and {r["id"] for r in old["issues"]} == FIXED)
    check(not result["issues"])
    for row, item in zip(rows, after[:count], strict=True):
        if row["id"] not in FIXED or row["polarity"] == "negative":
            continue
        hit = item["matches"][0]
        proof = hit["comparison"]
        check(hit["node"]["id"] == row["target"] and proof["candidate_only"])
        check(proof["relation"] == "related" and proof["signals"] and all(s in row["text"] for s in proof["signals"]))
        check(proof["strength"] == ("reference" if row["id"] == "holdout9" else "strong"))
        check(proof["lines"] == ([1, 2] if row["expected"] == "joined" else [1]))
        if row["expected"] == "joined":
            check({"炮塔2", "发射", "等待", "三秒"} <= set(proof["signals"]))
    return result["totals"]


def history(mode, reader, files, pin, original, old):
    rows = labels() + cases(mode)
    records = rows + scenarios(reader)
    requests = query([r["text"] for r in records])
    check(len(records) == (386 if mode == "author" else 344))
    for q, record in zip(requests, records, strict=True):
        q["id"] = record["id"]
    before, after = run(original, old, requests), run(files, pin, requests)
    changed = [q["id"] for q, a, b in zip(requests, before, after, strict=True) if a != b]
    print(mode, "paired", len(records), "changed", changed, flush=True)
    check(sorted(changed) == sorted(FIXED))
    return dict(paired=len(records), changes=changed, totals=compare(rows, before, after))


def integrity(home, mode, files, view, pin, old, original, base):
    check(old["zip_sha256"] == pin["parent_zip_sha256"] and pin["baseline"] == old["snapshot_id"])
    check(set(files) == set(original))
    check({n for n in files if files[n] != original[n]} == {"reader25.py", "ranking.py", "view.json", "counterexamples.json"})
    check(files["ranking.py"].startswith(original["ranking.py"]))
    check(set(view) == set(base))
    check({k for k in view if view[k] != base[k]} == {"snapshot_id", "retrieval", "baseline"})
    index = parse(original["counterexamples.json"])
    index["snapshot_id"] = pin["snapshot_id"]
    current = parse(files["counterexamples.json"])
    reader = Examples(home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], mode, pin["baseline"], pin["filter_sha256"])
    other = trusted("author" if mode == "evaluation" else "evaluation")
    rejects(Examples, home / mode, other["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], other["mode"], pin["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], other["filter_sha256"])
    for slug, kinds in (("history", ["coexists", "different"]), ("merge", ["different", "insufficient"])):
        ref = target(slug)
        data = reader.lookup(ref)
        if mode == "evaluation":
            check(data["status"] == "ref_missing" and ref not in view["nodes"])
            continue
        group = current["counterexamples"][ref]
        check(data["status"] == "ok" and data["parents"] == view["nodes"][ref]["parents"])
        check([e["kind"] for e in data["counterexamples"][1:]] == kinds)
        check(all(e["origin"] == "constructed" for e in data["counterexamples"]))
        check("Partial evidence" in view["nodes"][ref]["review_notes"][0])
        fields = ("description", "similarity", "distinction")
        rows = (HERE / "author.psv").read_text("utf8").splitlines()
        for example in data["counterexamples"][1:]:
            prefix = slug + "|" + example["kind"] + "|"
            expected, = [r.removeprefix(prefix).split("|") for r in rows if r.startswith(prefix)]
            check(expected == [example[k][lang] for k in fields for lang in ("zh", "en")])
        del group["examples"][1:]
    check(current == index)
    missing = next(ref for ref in sorted(reader.references) if ref not in reader.entries["counterexamples"])
    check(reader.lookup(missing)["status"] == "unknown")
    return reader


def verify(home, mode):
    pin = trusted(mode)
    files, view = verified(home / mode, pin)
    old, original, base = parent(mode)
    reader = integrity(home, mode, files, view, pin, old, original, base)
    results = history(mode, reader, files, pin, original, old)
    controls = {target(key) for _, key, _ in phrases()} & view["nodes"].keys()
    check(len(controls) == (11 if mode == "author" else 1))
    requests = query([text for _, _, text in phrases()])
    check(len(requests) == 156 and run(original, old, requests) == run(files, pin, requests))
    print(mode, "v2.9 paired short responses identical", len(requests), flush=True)
    print(mode, "additional v2.8 historical diagnostic comparison follows", flush=True)
    pin28, files28 = prior28(mode)
    results.update(snapshot=pin["snapshot_id"], short=short_suite(files, pin, files28, pin28),
                   prior_composites=behavior(files, pin, controls), probes=paraphrases(view, files, pin))
    return results


if __name__ == "__main__":
    exercise()
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else output_directory()
    report = {m: verify(folder, m) for m in ("evaluation", "author")}
    print(canonical(report).decode("utf8"))
