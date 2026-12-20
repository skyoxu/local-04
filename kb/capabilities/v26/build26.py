"""Build optional v2.6 companions on top of immutable v2.5 catalogs. ADR-0045."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "v25"))
from build25 import HERE, OUT, check, canonical, digest, load, store, parse, archive, publish, ident

DEST = OUT.with_name("capability-v2.6")


def base(mode):
    pin = load(HERE / (mode + ".json"))
    folder = OUT / mode
    check(pin == load(folder / "receipt.json"))
    check(digest((folder / "bundle.zip").read_bytes()) == pin["zip_sha256"])
    for name, value in load(HERE / (mode + ".verified.json"))["sha256"].items():
        check(digest((folder / name).read_bytes()) == value)
    with ZipFile(folder / "bundle.zip") as source:
        files = {name: source.read(name) for name in source.namelist()}
    return pin, files


def examples(mode, view):
    rows = {}
    ids = {node["id"]: ref for ref, node in view["nodes"].items()}
    sources = ["common"] if mode == "evaluation" else ["common", "author"]
    for name in sources:
        for line in (ROOT / (name + ".psv")).read_text("utf-8").splitlines():
            short, kind, zh, en, why, reason, clue, distinction = line.split("|")
            ref = ids[ident(short)]
            node = view["nodes"][ref]
            check(node["level"] == "L2" and node["id"].startswith("definition."))
            parents = node["parents"]
            check(all((view["documents"][key]["source"] == "a2z") == (name == "author") for key in parents))
            bucket = rows.setdefault(ref, dict(definition_sha256=node["sha256"], parents=parents, examples=[]))
            example = dict(kind=kind, origin="constructed", description=dict(zh=zh, en=en),
                           similarity=dict(zh=why, en=reason), distinction=dict(zh=clue, en=distinction))
            check(kind in ("different", "insufficient", "coexists") and example not in bucket["examples"])
            bucket["examples"].append(example)
    return rows


def review(view, rows):
    findings = {}
    for ref, node in view["nodes"].items():
        if node["level"] != "L2":
            continue
        if ref in rows:
            reason = "examples_available"
        elif "map" in node:
            reason = "occurrence_only"
        elif ref.startswith(("play.", "task.")):
            reason = "project_or_task_scope"
        elif ref.startswith("variant."):
            reason = "existing_reviewed_comparison"
        elif ref.startswith("definition.c:"):
            reason = "needs_independent_review"
        else:
            reason = "no_reviewed_contrast_yet"
        findings[ref] = reason
    return dict(reasons=findings, summary=Counter(findings.values()))


def build(mode):
    old, files = base(mode)
    view = parse(files["view.json"])
    rows = examples(mode, view)
    index = {k: old[k] for k in ("mode", "snapshot_id", "filter_sha256", "catalog_version")}
    index.update(schema="local-counterexamples.v1", counterexamples=rows)
    files["counterexamples.json"] = canonical(index)
    files["contrast.py"] = (ROOT / "contrast.py").read_bytes()
    with TemporaryDirectory(dir=OUT.parent) as td:
        folder = Path(td) / mode
        folder.mkdir()
        archive(folder, files)
        store(folder / "review.json", review(view, rows))
        pin = dict(old, parent_zip_sha256=old["zip_sha256"], zip_sha256=digest((folder / "bundle.zip").read_bytes()),
                   counterexamples_sha256=digest(files["counterexamples.json"]), reader_sha256=digest(files["contrast.py"]),
                   review_sha256=digest((folder / "review.json").read_bytes()))
        store(folder / "receipt.json", pin)
        anchor = dict(pin, receipt_sha256=digest((folder / "receipt.json").read_bytes()))
        if (ROOT / (mode + ".json")).exists():
            check(anchor == load(ROOT / (mode + ".json")))
        publish(folder, DEST / mode)
        store(ROOT / (mode + ".json"), anchor)
        print(mode, pin["snapshot_id"], pin["zip_sha256"], len(rows), flush=True)


if __name__ == "__main__":
    build("evaluation")
