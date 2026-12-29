"""Paired offline regression and external receipt checks. ADR-0043/44/45."""
import sys
from pathlib import Path

from build211 import OUT, canonical, check, parent, parse, trusted, verified
from check29 import (Examples, behavior, cases, labels, paraphrases, phrases, query, rejects,
                     run, scenarios, short_suite, target)
from check28 import assess, project
from build29 import parent as prior28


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
    paired = {k: [project(i) for i in answers[:len(rows)]]
              for k, answers in (("v23", before), ("v24", after))}
    check(before[len(rows):] == after[len(rows):])
    result = assess(rows, paired)
    if result["issues"]:
        print(result["issues"][:4])
    check(not result["issues"])
    return dict(paired=len(records), changes=changed, totals=result["totals"])


def integrity(home, mode, files, view, pin, old, original, base):
    check(old["zip_sha256"] == pin["parent_zip_sha256"] and pin["baseline"] == old["snapshot_id"])
    check(set(files) == set(original))
    check({n for n in files if files[n] != original[n]} == {"reader25.py", "ranking.py", "view.json", "counterexamples.json"})
    check(files["ranking.py"].startswith(original["ranking.py"]))
    check(set(view) == set(base))
    check({k for k in view if view[k] != base[k]} == {"snapshot_id", "retrieval", "baseline"})
    index = parse(original["counterexamples.json"])
    index["snapshot_id"] = pin["snapshot_id"]
    check(parse(files["counterexamples.json"]) == index)
    reader = Examples(home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], mode, pin["baseline"], pin["filter_sha256"])
    other = trusted("author" if mode == "evaluation" else "evaluation")
    rejects(Examples, home / mode, other["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], other["mode"], pin["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], other["filter_sha256"])
    for slug in ("history", "merge"):
        data = reader.lookup(target(slug))
        check(data["status"] == ("ok" if mode == "author" else "ref_missing"))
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
    before, after = run(original, old, requests), run(files, pin, requests)
    check(len(before) == len(after) == 156)
    changes = []
    for i, ((kind, _, _), a, z) in enumerate(zip(phrases(), before, after, strict=True)):
        if a != z:
            changes.append(i)
            check(kind in ("variant", "diagnostic"))
    print(mode, "paired short responses", len(requests), "changed", changes, flush=True)
    pin28, files28 = prior28(mode)
    results.update(snapshot=pin["snapshot_id"], short=short_suite(files, pin, files28, pin28),
                   prior_composites=behavior(files, pin, controls), probes=paraphrases(view, files, pin))
    return results


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    report = {m: verify(folder, m) for m in ("evaluation", "author")}
    print(canonical(report).decode("utf8"))
