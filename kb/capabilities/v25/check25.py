"""Offline identical-reader comparisons and immutable evidence. ADR-0045."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
import sys

from build25 import HERE, PREV, OLD, OUT, table, ident, load, store, parent, convert
from reader import canonical, check, digest, parse
from reader24 import ScopedReader
from benchmark24 import labels, execute, project, assess
from verify24 import header, all_works


def cases(mode):
    rows = []
    records = table("behaviors")
    if mode == "author":
        records += table("creative")
    for slug, _, _, _, _, en, zh, _, near, _, _, negative in records:
        rows.append((ident("c:" + slug), en, zh, negative, ident(near)))
    for short, en, zh, near, negative in table("translations"):
        rows.append((ident(short), en, zh, negative, ident(near)))
    result = []
    for target, en, zh, negative, near in rows:
        for lang, text in (("en", en), ("zh", zh), ("negative", negative)):
            result.append(dict(id=target + "-" + lang, target=target, near=near, text=text, group=lang,
                               expected="any", split="catalog", polarity="negative" if lang == "negative" else "positive"))
    result.append(dict(id="cancel-natural", target=ident("c:queue_refund"), near=ident("o:crafting_queue"),
                       text="取消在建订单全额返款", group="zh", expected="any", split="natural", polarity="positive"))
    return result


def evaluate(mode, root, pin, before, files):
    rows = (labels() if mode == "evaluation" else []) + cases(mode)
    queries = [dict(id=r["id"], level="L2", profile="D", command="query", text=r["text"], limit=10) for r in rows]
    result, times = {}, {}
    with TemporaryDirectory(dir=OUT) as temp, ZipFile(OLD / mode / "bundle.zip") as arc:
        for name in (*before["retrieval"], "view.json"):
            arc.extract(name, temp)
        for loc, tag, receipt, mod in [(temp, "v24", before, "reader24"), (root, "v25", pin, "reader25")]:
            items, times[tag] = execute(loc, mod, receipt, queries)
            result[tag] = [project(i) for i in items]
    if mode == "evaluation":
        old = load(OLD / mode / "frozen.json")
        check(old["v24"] == result["v24"][:len(old["v24"])])
    report = assess(rows, {"v23": result["v24"], "v24": result["v25"]})
    report["versions"] = ["v2.4", "v2.5"]
    report["changed"] = [r["id"] for r, a, b in zip(rows, result["v24"], result["v25"], strict=True) if a != b]
    for case in report["issues"]:
        print(case["id"], case["issues"], flush=True)
    print(report["totals"]["catalog"], flush=True)
    check(not any(x["split"] == "catalog" for x in report["issues"]))
    if mode == "evaluation":
        check([e["id"] for e in report["issues"] if e["split"] != "natural"] == load(PREV / "acceptance.json")["open_cases"])
    files.update({"comparison.json": report, "frozen.json": dict(result, queries=queries)})
    return times


def call(root, receipt, payload, expected=0):
    cmd = [sys.executable, "-I", "-B", "reader25.py", "--mode", receipt["mode"],
           "--view-sha256", receipt["view_sha256"]]
    response = subprocess.run(cmd, cwd=root, input=canonical(payload), capture_output=True, timeout=180)
    check(response.returncode == expected and not response.stderr)
    return parse(response.stdout)


def probe(root, reader, receipt, files):
    head = header(receipt)
    mode = receipt["mode"]
    request = dict(load(OLD / mode / "smoke.request.json"), **head)
    items = call(root, receipt, request)["items"]
    check(items == [reader.one(row) for row in request["items"]])
    check([r["status"] for r in items] == [r["status"] for r in load(OLD / mode / "smoke.expected.json")])
    files.update({"smoke.request.json": request, "smoke.expected.json": items})
    check(reader.run(dict(request, filter_sha256="0" * 64))["status"] == "isolation_failed")
    check(reader.run(dict(request, snapshot_id=receipt["baseline"]))["status"] == "snapshot_missing")
    check(reader.run(dict(request, mode="author" if mode == "evaluation" else "evaluation"))["status"] == "isolation_failed")
    check(reader.one(dict(id="bad", command="open", ref="definition.c:swing_limit@9.8.7"))["status"] == "version_missing")
    for command in ("open", "relations"):
        status = reader.one(dict(id="source", command=command, ref="play.bin_bit@0.2.0"))["status"]
        check(status == ("ok" if mode == "author" else "id_missing"))
    if mode == "evaluation":
        for term in ("bin_bit", "input.expiry", "限时双向归类", "Timed binary sorting"):
            check(not reader.one(dict(id="alias", command="query", text=term))["total"])
    return all_works(reader)


def audit(view, reader, changes):
    nodes = view["nodes"]
    check(all(e.get("definition") in nodes for e in view["edges"] if "definition" in e))
    check(len({(e["from"], e["to"], e["kind"], e["key"]) for e in view["edges"]}) == len(view["edges"]))
    refs = {row["id"]: r for r, row in nodes.items()}
    for change in changes:
        ref = change["after"]
        item = reader.one(dict(id="open", command="open", ref=ref))
        check(item["status"] == "ok" and item["node"]["provenance"])
        if change["kind"] == "alias":
            check(reader.one(dict(id="old", command="open", ref=change["before"]))["status"] == "version_missing")
            continue
        kind = "supports" if change["kind"] == "link" else "uses_definition"
        reply = reader.one(dict(id="edge", command="relations", ref=change["before"], kind=kind, limit=512))
        check(any(e["to"] == ref and e["pointer"] == change["pointer"] for e in reply["edges"]))
        if kind == "uses_definition":
            node = nodes[ref]
            check(node["quote"] in item["originals"][0]["text"].replace("\r\n", "\n"))
            check(change["near"] in nodes and change["near"] != ref)
    check(len(refs) == len(nodes))
    return Counter(e["kind"] for e in view["edges"])


def verify(mode, extension=None):
    pin = load(HERE / (mode + ".json"))
    folder = OUT / mode
    check(load(folder / "receipt.json") == pin and digest((folder / "bundle.zip").read_bytes()) == pin["zip_sha256"])
    check(digest((folder / "ledger.json").read_bytes()) == pin["ledger_sha256"])
    before, view, files, audit_log = convert(mode, extension)
    check(pin["parent_zip_sha256"] == before["zip_sha256"] and audit_log == load(folder / "ledger.json"))
    check(view["snapshot_id"] == pin["snapshot_id"] and digest(files["view.json"]) == pin["view_sha256"])
    results = {}
    with TemporaryDirectory(dir=OUT) as tmp, ZipFile(folder / "bundle.zip") as archive:
        check(sorted(archive.namelist()) == sorted(files))
        check(all(archive.read(name) == data for name, data in files.items()))
        root = Path(tmp)
        archive.extractall(root)
        reader = ScopedReader(view, root)
        edges = audit(view, reader, audit_log["changes"])
        times = evaluate(mode, root, pin, before, results)
        works = probe(root, reader, pin, results)
        check(works == load(PREV / "acceptance.json")["work_lookup"])
    if not (folder / "timing.json").exists():
        store(folder / "timing.json", times)
    for name, record in results.items():
        store(folder / name, record)
    seal = dict(snapshot_id=pin["snapshot_id"], edges=edges, work_lookup=works, counts=audit_log["counts"],
                sha256={name: digest((folder / name).read_bytes()) for name in [*results, "receipt.json", "ledger.json"]})
    store(HERE / (mode + ".verified.json"), seal)
    print("Verified", mode, seal["snapshot_id"], works, flush=True)


if __name__ == "__main__":
    verify("evaluation")
