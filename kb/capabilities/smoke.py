"""Verify trusted receipts, replay standalone ZIPs and audit projected references (ADR-0040)."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from reader import canonical, check, digest, fingerprint, parse, Reader

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "artifacts/kb/capability-v2"


def load(path):
    return parse(path.read_bytes())


def verify_policy(info, policy):
    if info["mode"] == "evaluation":
        check(isinstance(policy, dict) and policy.get("sources") == ["a2z"])
        check(info["filter_sha256"] == fingerprint(
            ["evaluation", info["stage"], policy["inventory_sha256"], policy]))
    else:
        check(policy is None)


def replay(folder, info):
    verify_policy(info, load(OUT / "policy.json") if info["mode"] == "evaluation" else None)
    args = [sys.executable, "-I", "-B", "reader.py", "--mode", info["mode"],
            "--view-sha256", info["view_sha256"]]
    archive = folder / "bundle.zip"
    check(digest(archive.read_bytes()) == info["zip_sha256"])
    with TemporaryDirectory(dir=OUT) as tmp, ZipFile(archive) as z:
        root = Path(tmp)
        check(z.testzip() is None and digest(z.read("view.json")) == info["view_sha256"])
        view = parse(z.read("view.json"))
        allowed = {"reader.py", "view.json"}
        for s, source in view["sources"].items():
            check(digest(z.read("LICENSE-" + s)) == source["notice_sha256"])
            allowed.add("LICENSE-" + s)
        for doc in view["documents"].values():
            name = "objects/" + doc["sha256"]
            check(digest(z.read(name)) == doc["sha256"])
            allowed.add(name)
        check(set(z.namelist()) == allowed and len(z.namelist()) == len(allowed))
        check(z.read("reader.py") == (HERE / "reader.py").read_bytes())
        z.extractall(root)
        request = (folder / "request.json").read_bytes()
        run = subprocess.run(args, cwd=root, input=request, capture_output=True, timeout=90)
        check(run.returncode == 0 and not run.stderr and parse(run.stdout) == load(folder / "expected.json"))
        for field in ("mode", "stage", "snapshot_id", "catalog_version", "filter_sha256", "sources"):
            check(info[field] == view[field])
        if info["mode"] == "evaluation":
            bad = dict(parse(request), filter_sha256="0" * 64)
            for attempt in (bad, {k: v for k, v in bad.items() if k != "filter_sha256"}):
                failed = subprocess.run(args, cwd=root, input=canonical(attempt), capture_output=True, timeout=90)
                check(failed.returncode == 6 and parse(failed.stdout) ==
                      {"schema": "local-capability.result.v2", "status": "isolation_failed"})
        if info["stage"] == "full":
            audit(Reader(view, root), z, info["mode"])
    print(info["stage"], info["mode"], "ok", flush=True)


def audit(reader, archive, mode):
    view = reader.view
    author = mode == "author"
    check(len(view["decisions"]) == len({d["key"] for d in view["decisions"]}) == 471)
    for key in view["changes"]["preserved"]:
        check(reader.reopen(key)["status"] == "ok")
    for key in ("input.sort_side", "input.expiry", "input.timed_sort", "gdd.bin_bit"):
        for command in ("open", "relations"):
            request = dict(id="test", command=command, ref=key + "@0.1.0")
            check(reader.one(request)["status"] == ("ok" if author else "id_missing"))
    if not author:
        raw = archive.read("view.json")
        check(all(term.encode("utf-8") not in raw for term in
                  ("bin_bit", "input.timed_sort", "input.expiry", "\u5206\u7c7b\u8d85\u65f6\u5224\u5b9a", "\u53cc\u5411\u9650\u65f6\u5224\u65ad")))
        check("a2z" not in view["sources"])
    originals = {}
    for key, doc in view["documents"].items():
        if key.startswith("gdi:data/source/maps/"):
            originals[key] = parse(archive.read("objects/" + doc["sha256"]))
        if key.startswith("glb:"):
            check(key.endswith("/game/README.md"))
    for edge in view["edges"]:
        if edge["kind"] not in ("depends_on", "uses_definition"):
            continue
        source = originals[edge["key"]]
        _, _, index, _, *tail = edge["pointer"].split("/")
        item = source["mechanics"][int(index)]
        node = reader.nodes[edge["from"]]
        check(node["map"] == source["slug"] and node["quality"] == source["metadata"]["quality_tier"])
        check(node["mechanic_slug"] == item["mechanic_slug"] and node["summary"] == item["expression"])
        if tail:
            target = reader.nodes[edge["to"]]
            check(target["map"] == node["map"])
            check(target["mechanic_slug"] == item["depends_on"][int(tail[0])])
        else:
            check(reader.nodes[edge["to"]]["original"] == item["mechanic_slug"])
    for task, phrase in (("atom_attack_cooldown", "spent immediately"),
                         ("atom_active_frames", "active_frames"), ("combo_boss", "attack_range")):
        node = reader.describe("task." + task + "@0.1.0")
        passages = [reader.nodes[p] for p in node["linked"] if reader.nodes[p]["level"] == "L3"]
        evidence = [p["pointer"] for p in passages if p.get("review_notes") and phrase in p["summary"]]
        check(evidence == [node["pointer"]])
        check({e["pointer"] for e in view["edges"] if e["from"] == node["ref"]
               and e["kind"] == "supports"} == set(evidence))
    for n in reader.nodes.values():
        if n["id"].startswith("task."):
            check(any(reader.nodes[r]["level"] == "L1" for r in reader.associated[n["id"] + "@" + n["version"]]))
    for phrase in ("\u80cc\u5305\u5df2\u6ee1", "\u80cc\u5305\u6ee1\u65f6\u9500\u6bc1", "\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305"):
        result = reader.one(dict(id="probe", command="query", text=phrase))
        check(result["comparison"] == ("insufficient" if phrase == "\u80cc\u5305\u5df2\u6ee1" else "equivalent"))
    name = max(reader.links, key=lambda r: len(reader.links[r]))
    page = dict(id="page", command="relations", ref=name, limit=512)
    first = reader.one(page)
    second = reader.one(dict(page, offset=512))
    found = {(e["direction"], e["kind"], e["node"]["ref"]) for e in first["edges"] + second["edges"]}
    check(len(found) == first["total"] == second["total"] == len(reader.links[name]))
    if not author:
        pairs = load(HERE / "pairs.json")
        report = []
        for zh, en in pairs["pairs"]:
            for profile in ("C", "D"):
                for text in (zh, en):
                    query = dict(id="pair", command="query", text=text, **pairs[profile])
                    result = reader.one(query)
                    report.append(dict(query=query, status=result["status"],
                                       refs=[m["node"]["ref"] for m in result["matches"]]))
        (OUT / "paired-replay.json").write_bytes(canonical(report) + b"\n")


if __name__ == "__main__":
    receipts = load(HERE / "receipts.json")
    check(receipts == load(OUT / "receipts.json"))
    check([(r["stage"], r["mode"]) for r in receipts] ==
          [(stage, mode) for stage in ("sample", "catalog", "full") for mode in ("author", "evaluation")])
    for receipt in receipts:
        folder = OUT / receipt["stage"] / receipt["mode"]
        check(receipt == load(folder / "receipt.json"))
        replay(folder, receipt)
