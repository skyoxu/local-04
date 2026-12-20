"""Compare reader output with and without the optional data, offline. ADR-0045."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys
import subprocess

from contrast import Examples
from build26 import ROOT, DEST, OUT, base, load, store, digest, check, parse, ident, review
from benchmark24 import execute, project
from check25 import call


def exercise(mode, pin, reader):
    folder = DEST / mode
    args = [sys.executable, "-B", "-I", str(ROOT / "contrast.py"), "--folder", str(folder),
            "--receipt-sha256", pin["receipt_sha256"], "--mode", mode,
            "--snapshot-id", pin["snapshot_id"], "--filter-sha256", pin["filter_sha256"]]
    ref = "definition.c:shield_absorb@0.1.0"
    check(parse(subprocess.check_output(args + ["--ref", ref])) == reader.lookup(ref))
    check(reader.lookup("definition.c:shield_absorb@0.2.0")["status"] == "ref_missing")
    check(reader.lookup("definition.o:oxygen@0.1.0")["status"] == "unknown")
    for key in ("receipt_sha256", "filter_sha256", "snapshot_id", "mode"):
        inputs = {k: pin[k] for k in ("receipt_sha256", "mode", "snapshot_id", "filter_sha256")}
        inputs[key] = ("author" if mode == "evaluation" else "evaluation") if key == "mode" else "0" * 64
        try:
            Examples(folder, **inputs)
        except ValueError:
            continue
        raise AssertionError("bad binding accepted")


def scenarios(reader):
    cases = []
    texts = {s.casefold() for group in reader.entries["counterexamples"].values()
             for example in group["examples"] for s in example["description"].values()}
    ids = {ref.split("@")[0]: ref for ref in reader.references}
    for line in (ROOT / "independent.psv").read_text("utf-8").splitlines():
        short, kind, text = line.split("|")
        ref = ids[ident(short)]
        check(text.casefold() not in texts and reader.lookup(ref)["status"] == "ok")
        cases.append(dict(id="probe" + str(len(cases)), target=ref, kind=kind, text=text))
    for ref in {case["target"] for case in cases}:
        check({case["kind"] for case in cases if case["target"] == ref} ==
              {"positive", "different", "insufficient", "coexists"})
    return cases


def compare(mode, root, pin, reader):
    folder = OUT / mode
    frozen = load(folder / "frozen.json")
    cases = scenarios(reader)
    extra = [dict(id=r["id"], level="L2", profile="D", command="query", text=r["text"], limit=10) for r in cases]
    batch = frozen["queries"] + extra
    with TemporaryDirectory(dir=DEST) as tmp, ZipFile(folder / "bundle.zip") as old:
        for name in (*pin["retrieval"], "view.json"):
            old.extract(name, tmp)
        before, first = execute(tmp, "reader25", load(folder / "receipt.json"), batch)
        after, second = execute(root, "reader25", pin, batch)
    check(before == after)
    check([project(i) for i in after[:len(frozen["queries"])]] == frozen["v25"])
    smoke = call(root, pin, load(folder / "smoke.request.json"))
    check(smoke["items"] == load(folder / "smoke.expected.json"))
    for row, result in zip(cases, after[-len(extra):], strict=True):
        refs = [m["node"]["ref"] for m in result["matches"]]
        check(len(set(refs)) == len(refs))
        row["rank"] = refs.index(row["target"]) + 1 if row["target"] in refs else 0
        row["refs"] = refs
        row["strength"] = [m["comparison"]["strength"] for m in result["matches"]]
    timing = DEST / mode / "timing.json"
    if not timing.exists():
        store(timing, dict(without=first, with_examples=second))
    return dict(unchanged=len(batch), mixed=len(smoke["items"]), new_rejections=0, lost=0, corrected=0,
                independent=cases, model_effect=None, paired_sha256=digest_bytes(before))


def digest_bytes(items):
    from reader import canonical
    return digest(canonical(items))


def verify(mode):
    folder = DEST / mode
    pin = load(ROOT / (mode + ".json"))
    reader = Examples(folder, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    exercise(mode, pin, reader)
    old, files = base(mode)
    check(old["zip_sha256"] == pin["parent_zip_sha256"])
    with TemporaryDirectory(dir=DEST) as td, ZipFile(folder / "bundle.zip") as archive:
        check(sorted(archive.namelist()) == sorted([*files, "contrast.py", "counterexamples.json"]))
        check(all(archive.read(name) == data for name, data in files.items()))
        check(archive.read("contrast.py") == (ROOT / "contrast.py").read_bytes())
        check(digest(archive.read("contrast.py")) == pin["reader_sha256"])
        view = parse(files["view.json"])
        rows = reader.entries["counterexamples"]
        check(review(view, rows) == load(folder / "review.json"))
        check(digest((folder / "review.json").read_bytes()) == pin["review_sha256"])
        for ref, group in rows.items():
            check(reader.lookup(ref)["status"] == "ok")
            for parent in group["parents"]:
                doc = view["documents"][parent]
                check(doc["source"] != "a2z" or mode == "author")
                check(doc["revision"] == pin["sources"][doc["source"]]["revision"])
                check(pin["sources"][doc["source"]]["license"])
        archive.extractall(td)
        report = compare(mode, Path(td), pin, reader)
    report.update(examples=sum(len(r["examples"]) for r in rows.values()), definitions=len(rows))
    store(folder / "comparison.json", report)
    seal = dict(comparison_sha256=digest((folder / "comparison.json").read_bytes()),
                probes_sha256=digest((ROOT / "independent.psv").read_bytes()),
                catalog=pin["snapshot_id"], definitions=len(rows), examples=report["examples"])
    store(ROOT / (mode + ".verified.json"), seal)
    print(mode, report["unchanged"], seal, flush=True)


if __name__ == "__main__":
    verify("evaluation")
