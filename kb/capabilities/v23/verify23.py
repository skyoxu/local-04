"""Offline paired comparison with frozen labels outside either ZIP. ADR-0043."""
from collections import defaultdict, Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from reader import REQUEST, canonical, check, digest, parse
from reader23 import ScopedReader
from release23 import HERE, BASE, PREV, OLD, OUT, FILES, inputs, load, store

sys.path.insert(0, str(BASE / "v21"))
import verify as previous


def run(root, receipt, payload, expected=0):
    file = "reader23.py" if receipt["catalog_version"] == "2026.12.4" else "reader22.py"
    cmd = [sys.executable, "-I", "-B", file, "--mode", receipt["mode"],
           "--view-sha256", receipt["view_sha256"]]
    process = subprocess.run(cmd, cwd=root, input=canonical(payload), capture_output=True, timeout=180)
    if process.returncode != expected or process.stderr:
        raise ValueError((process.returncode, process.stderr[:180], process.stdout[:180]))
    return parse(process.stdout)


def header(receipt):
    return dict(schema=REQUEST, mode=receipt["mode"], snapshot_id=receipt["snapshot_id"],
                filter_sha256=receipt["filter_sha256"])


def cases():
    data = []
    for split in ("scenarios", "holdout"):
        for i, line in enumerate((HERE / (split + ".psv")).read_text("utf8").splitlines()):
            scenario, target, text = line.split("|")
            item = dict(id=split + str(i), text=text, command="query", level="L2", limit=10, profile="D")
            data.append(dict(split=split, scenario=scenario, target=target, item=item))
    check(len({row["item"]["text"] for row in data}) == len(data))
    return data


def projection(reply):
    return dict(total=reply["total"], status=reply["status"],
                hits=[dict(id=m["node"]["id"], work=m["node"].get("map"), term=m["matched"],
                           basis=m["comparison"].get("basis"), relation=m["comparison"]["relation"],
                           parents=m["node"]["parents"]) for m in reply["matches"]])


def paired(root, receipt, engine, rows):
    answers = []
    for offset in range(0, len(rows), 32):
        items = [r["item"] for r in rows[offset:offset+32]]
        request = dict(header(receipt), items=items)
        response = run(root, receipt, request)
        check(response["status"] == "batch")
        for item, result in zip(items, response["items"], strict=True):
            check(item["id"] == result["id"] and len(result["matches"]) <= 10)
            if engine:
                check(engine.one(item) == result)
                check(all(m["comparison"]["relation"] in ("related", "insufficient") and
                          m["node"]["provenance"] and m["comparison"]["basis"] for m in result["matches"]))
            answers.append(projection(result))
    return answers


def assess(row, answer):
    hits = answer["hits"]
    target = row["target"]
    if row["scenario"] == "reverse":
        good = (not hits if target == "-" else bool(hits) and all(
            h["work"] == target and h["basis"] == "work" and h["relation"] == "insufficient" for h in hits))
        return "reverse_ok" if good else "reverse_error"
    if target == "-":
        return "false_positive" if hits else "correct_rejection"
    ids = [h["id"] for h in hits]
    if target not in ids:
        return "miss"
    return "first" if ids[0] == target else "lower"


def evaluate(root, receipt, reader, previous_pin):
    rows = cases()
    folder = OUT / "evaluation"
    with TemporaryDirectory(dir=OUT) as tmp, ZipFile(OLD / "evaluation/bundle.zip") as archive:
        for file in ("view.json", "reader.py", "reader22.py"):
            archive.extract(file, tmp)
        old = paired(tmp, previous_pin, None, rows)
    current = paired(root, receipt, reader, rows)
    store(folder / "frozen.json", dict(before=old, after=current, questions=rows,
                                      before_pin=previous_pin["zip_sha256"], after_pin=receipt["zip_sha256"]))
    report = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    failures = []
    for row, before, after in zip(rows, old, current, strict=True):
        split, group = row["split"], row["scenario"]
        for release, answer in [("v22", before), ("v23", after)]:
            verdict = assess(row, answer)
            report[split][group][release][verdict] += 1
            if release == "v23" and verdict in ("false_positive", "miss", "reverse_error"):
                failures.append(dict(row, actual=answer))
    store(folder / "comparison.json", dict(results=report, errors=failures,
                                         frozen_sha256=digest((folder / "frozen.json").read_bytes())))
    print("errors", [r["item"]["id"] for r in failures], flush=True)


def archive_view(archive, pin, base, files):
    raw = archive.read("view.json")
    check(digest(raw) == pin["view_sha256"])
    view = parse(raw)
    check(view["baseline"] == base["snapshot_id"])
    for key in ("nodes", "edges", "decisions", "sources", "documents", "changes", "filter_sha256", "stage"):
        check(view[key] == base[key])
    for key in ("mode", "sources", "snapshot_id", "catalog_version", "filter_sha256", "retrieval"):
        check(view[key] == pin[key])
    for name in FILES:
        files[name] = (HERE / name).read_bytes()
        check(digest(files[name]) == pin["retrieval"][name])
    files["view.json"] = raw
    check(sorted(archive.namelist()) == sorted(files))
    check(all(archive.read(name) == value for name, value in files.items()))
    if pin["mode"] == "evaluation":
        check("a2z" not in view["sources"])
        for value in ("bin_bit", "input.sort_side", "input.timed_sort", "input.expiry", "Classification timeout"):
            check(all(value.encode() not in files[name] for name in (*FILES, "view.json")))
    return view


def smoke(root, receipt, reader):
    folder = OUT / receipt["mode"]
    request = dict(load(OLD / receipt["mode"] / "smoke.request.json"), **header(receipt))
    reply = run(root, receipt, request)
    rows = reply["items"]
    check([r["id"] for r in rows] == [r["id"] for r in request["items"]])
    check(all(r["matches"][0]["node"]["id"] == "save.mark" for r in rows[:2]))
    check(rows[2]["total"] > 3 and rows[3]["total"] == rows[4]["total"] == rows[10]["total"] == 0)
    check([r["comparison"] for r in rows[5:8]] == ["equivalent", "equivalent", "insufficient"])
    check(rows[8]["total"] > 3 and rows[-1]["status"] == "invalid_request" and rows[-3]["total"] == 2)
    check(any(e["from"] == request["items"][-3]["ref"] for e in rows[-2]["edges"]))
    for item, result in zip(request["items"], rows, strict=True):
        check(result == reader.one(item))
    store(folder / "smoke.request.json", request)
    store(folder / "smoke.expected.json", rows)
    aliases = ["input.expiry", "分类超时判定", "限时双向归类", "Timed binary sorting"]
    counts = [reader.one(dict(command="query", id="alias", text=t, level="L1"))["total"] for t in aliases]
    check(all((n > 0) == (receipt["mode"] == "author") for n in counts))
    return counts


def all_works(engine):
    index = engine._index
    records = set()
    for slug, refs in index.by_work.items():
        response = engine.one(dict(command="query", text="work:" + slug, id="work", level="L2", limit=50))
        check(set(refs) <= {m["node"]["ref"] for m in response["matches"]})
        check(all(m["comparison"]["basis"] == "work" for m in response["matches"]))
        records.update(refs)
        check(not engine.one(dict(command="query", text=slug, id="bare", level="L2"))["total"])
    return dict(games=len(index.by_work), map_entries=len(records))


def verify(pin):
    mode = pin["mode"]
    folder = OUT / mode
    original, base, files = inputs(mode)
    check(pin["parent_zip_sha256"] == original["zip_sha256"] and load(folder / "receipt.json") == pin)
    check(digest((folder / "bundle.zip").read_bytes()) == pin["zip_sha256"])
    store(folder / "coverage.json", load(OLD / mode / "coverage.json"))
    with TemporaryDirectory(dir=OUT) as tmp, ZipFile(folder / "bundle.zip") as archive:
        root = Path(tmp)
        view = archive_view(archive, pin, base, files)
        archive.extractall(root)
        reader = ScopedReader(view, root)
        report = previous.audit_rows(reader, pin)
        report["aliases"] = smoke(root, pin, reader)
        report["work_lookup"] = all_works(reader)
        print(mode, report["work_lookup"], flush=True)
        report["isolation"] = previous.isolation(root, pin, header(pin))
        if mode == "evaluation":
            report["pairs"] = previous.bilingual(root, pin, header(pin))
            report["capability_pairs"] = previous.capability_pairs(root, pin, header(pin))
            report["scopes"] = previous.scopes(root)
            evaluate(root, pin, reader, original)
        store(folder / "verified.json", report)
        print(mode, "verified", flush=True)


def confirm_evidence(folder=OUT / "evaluation"):
    expected = load(HERE / "acceptance.json")
    for name, digest_value in expected["labels"].items():
        check(digest((HERE / name).read_bytes()) == digest_value)
    record = load(folder / "frozen.json")
    report = load(folder / "comparison.json")
    check(record["questions"] == cases())
    check(len(record["after"]) == len(record["before"]) == len(record["questions"]))
    check(report["frozen_sha256"] == digest((folder / "frozen.json").read_bytes()) == expected["frozen_sha256"])
    check(expected["comparison_sha256"] == digest((folder / "comparison.json").read_bytes()))
    check([row["item"]["id"] for row in report["errors"]] == expected["open_cases"])
    for mode in ("author", "evaluation"):
        evidence = load(OUT / mode / "verified.json")
        check(evidence["work_lookup"] == expected["work_lookup"])
    print("Frozen comparison confirmed. Open cases:", expected["open_cases"])


if __name__ == "__main__":
    pins = load(HERE / "receipts.json")
    check(pins == load(OUT / "receipts.json") and [p["mode"] for p in pins] == ["author", "evaluation"])
    previous.run = run
    previous.OUT = OUT
    for pin in pins:
        verify(pin)
    confirm_evidence()
