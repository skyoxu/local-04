"""Extend the frozen optional index with author-only contrasts. ADR-0045."""
from build26 import ROOT, DEST, build, load, store, digest, check
from check26 import verify
from contrast import Examples


def open_index(mode):
    pin = load(ROOT / (mode + ".json"))
    return Examples(DEST / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])


def audit():
    evaluation = open_index("evaluation")
    author = open_index("author")
    common = evaluation.entries["counterexamples"]
    full = author.entries["counterexamples"]
    check(set(common) < set(full))
    check(all(full[ref] == value for ref, value in common.items()))
    for ref in full.keys() - common.keys():
        check(evaluation.lookup(ref)["status"] == "ref_missing")
        check(author.lookup(ref)["status"] == "ok")
        check(all(parent.startswith("a2z:") for parent in full[ref]["parents"]))
    for mode in ("author", "evaluation"):
        check(digest((DEST / mode / "comparison.json").read_bytes()) ==
              load(ROOT / (mode + ".verified.json"))["comparison_sha256"])
    store(ROOT / "receipts.json", [load(ROOT / (m + ".json")) for m in ("author", "evaluation")])
    print("Additional author-only definitions", len(full) - len(common))


if __name__ == "__main__":
    open_index("evaluation")
    build("author")
    verify("author")
    audit()
