"""Isolated regressions of the actual archives. ADR-0044/0045."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build27 import HERE, OUT, canonical, check, load, digest, parse, parent, validate
from benchmark24 import labels, execute, project, assess
from check25 import cases
sys.path.insert(0, str(HERE.parent / "v26"))
from check26 import scenarios
from contrast import Examples


def verified(folder, pin):
    raw = (folder / "receipt.json").read_bytes()
    check(dict(parse(raw), receipt_sha256=digest(raw)) == pin)
    check(digest((folder / "bundle.zip").read_bytes()) == pin["zip_sha256"])
    with ZipFile(folder / "bundle.zip") as z:
        check(not z.testzip())
        files = {name: z.read(name) for name in z.namelist()}
        check(len(files) == len(z.namelist()))
    for name, sha in pin["retrieval"].items():
        check(digest(files[name]) == sha)
    check(digest(files["view.json"]) == pin["view_sha256"])
    view = parse(files["view.json"])
    validate(view)
    for field in ("mode", "snapshot_id", "retrieval", "catalog_version", "filter_sha256"):
        check(pin[field] == view[field])
    return files, view


def run(files, pin, queries):
    with TemporaryDirectory() as td:
        for name in (*pin["retrieval"], "view.json"):
            check(name in {"reader.py", "reader25.py", "view.json", "ranking.py", "evidence.py", "senses.py"})
            (Path(td) / name).write_bytes(files[name])
        return execute(td, "reader25", pin, queries)[0]


def paraphrases(view, files, pin):
    from controls27 import PAIRS
    labels_by_ref = {}
    for edge in view["edges"]:
        if edge["kind"] == "supports":
            labels_by_ref.setdefault(edge["from"], set()).add(edge["to"].split("@")[0])
    questions = [(tag, text, truth) for tag, y, n in PAIRS for text, truth in ((y, True), (n, False))]
    queries = [dict(id=str(i), command="query", text=q[1], profile="D", level="L2", limit=10)
               for i, q in enumerate(questions)]
    answers = run(files, pin, queries)
    for row, (tag, text, truth) in zip(answers, questions, strict=True):
        matched = any(tag in labels_by_ref.get(m["node"]["ref"], set()) and
                      m["comparison"]["strength"] == "strong" and m["comparison"]["relation"] == "related"
                      for m in row["matches"])
        if matched != truth:
            raise ValueError((tag, text, truth, row["status"]))
    print("Contrast probes passed", len(questions), flush=True)
    return len(questions)


def regression(home, mode):
    pin, = [p for p in load(HERE / "receipts.json") if p["mode"] == mode]
    if home == OUT:
        check(pin in load(OUT / "receipts.json"))
    files, view = verified(home / mode, pin)
    old, original = parent(mode)
    base = parse(original["view.json"])
    check(old["zip_sha256"] == pin["parent_zip_sha256"] and pin["baseline"] == old["snapshot_id"])
    check(set(files) == set(original))
    check({n for n in files if files[n] != original[n]} == {"ranking.py", "view.json", "counterexamples.json"})
    check({k for k in view if view[k] != base[k]} == {"snapshot_id", "retrieval", "baseline"})
    check(view["documents"] == base["documents"] and view["nodes"] == base["nodes"])
    check(("a2z" in view["sources"]) == (mode == "author"))
    index = parse(original["counterexamples.json"])
    check(dict(index, snapshot_id=pin["snapshot_id"]) == parse(files["counterexamples.json"]))
    reader = Examples(home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    prior = labels() + cases(mode)
    probes = scenarios(reader)
    queries = [dict(command="query", id=r["id"], text=r["text"], limit=10, level="L2", profile="D")
               for r in prior + probes]
    before = run(original, old, queries)
    after = run(files, pin, queries)
    changed = [q["id"] for q, b, a in zip(queries, before, after, strict=True) if b != a]
    both = {which: [project(i) for i in answers[:len(prior)]]
            for which, answers in (("v23", before), ("v24", after))}
    report = assess(prior, both)
    print(mode, "paired", len(queries), "changed", changed, "legacy issues",
          [(i["id"], i["issues"]) for i in report["issues"]][:12], flush=True)
    check(not changed)
    return dict(probes=paraphrases(view, files, pin), snapshot=pin["snapshot_id"], zip_sha256=pin["zip_sha256"], paired=len(queries),
                unchanged=len(queries)-len(changed), differences=changed, totals=report["totals"],
                existing_issues=report["issues"], counterexamples=len(probes))


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    report = {mode: regression(folder, mode) for mode in ("evaluation", "author")}
    if folder == OUT:
        (folder / "regression.json").write_bytes(canonical(report))
