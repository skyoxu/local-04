"""Verify whole-view deltas and exercise the shipped CLI. ADR-0042."""
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from reader import REQUEST, canonical, check, digest, parse, Reader
from reader22 import ScopedReader
from build import HERE, OLD, OUT, PREV, load, parent, pairs, metrics, store
from review import frozen, inheritance
import verify as previous


def run(root, receipt, payload, expected=0):
    cmd = [sys.executable, "-I", "-B", "reader22.py", "--mode", receipt["mode"],
           "--view-sha256", receipt["view_sha256"]]
    process = subprocess.run(cmd, cwd=root, input=canonical(payload), capture_output=True, timeout=180)
    if process.returncode != expected or process.stderr:
        raise ValueError((process.returncode, process.stderr[:200], process.stdout[:180]))
    return parse(process.stdout)


def check_archive(folder, archive, receipt, base):
    raw = archive.read("view.json")
    check(digest(raw) == receipt["view_sha256"])
    view = parse(raw)
    for key in ("mode", "sources", "snapshot_id", "catalog_version", "filter_sha256", "baseline"):
        check(view[key] == receipt[key])
    check(view["baseline"] == base["snapshot_id"] and view["documents"] == base["documents"])
    check(view["sources"] == base["sources"] and view["filter_sha256"] == base["filter_sha256"])
    for name, sha in receipt["evidence"].items():
        check(digest((folder / name).read_bytes()) == sha)
    allowed = {"view.json", "reader.py", "reader22.py", "scopes.py"}
    for item in ("reader.py", "reader22.py", "scopes.py"):
        check(archive.read(item) == ((PREV if item == "scopes.py" else HERE) / item).read_bytes())
    for source, item in view["sources"].items():
        name = "LICENSE-" + source
        check(digest(archive.read(name)) == item["notice_sha256"])
        allowed.add(name)
    for doc in view["documents"].values():
        name = "objects/" + doc["sha256"]
        check(digest(archive.read(name)) == doc["sha256"])
        allowed.add(name)
    check(len(archive.namelist()) == len(allowed) and set(archive.namelist()) == allowed)
    if receipt["mode"] == "evaluation":
        check("a2z" not in view["sources"])
        for term in ("bin_bit", "input.sort_side", "input.timed_sort", "input.expiry", "Classification timeout"):
            check(term.encode() not in raw)
    check(all(view["nodes"][r] == n for r, n in base["nodes"].items()))
    check(set(view["nodes"]) - set(base["nodes"]) == set(view["changes"]["added"]))
    check([e for e in base["edges"] if e["kind"] != "supports"] ==
          [e for e in view["edges"] if e["kind"] != "supports"])
    return view


def check_graph(reader, folder, base):
    view = reader.view
    _, _, cohort = frozen(base)
    ledger, delta = load(folder / "ledger.json"), load(folder / "delta.json")
    check(len(ledger) == len(cohort) == 424 and {r["key"] for r in ledger} == cohort.keys())
    check(all(row["previous"] == "material" and row["reason"] for row in ledger))
    check(delta["before"] == metrics(base, True) and delta["after"] == metrics(view))
    check(load(folder / "decisions.json") == view["decisions"])
    by_key = {row["key"]: row for row in view["decisions"]}
    check(len(by_key) == 471 and all(r == by_key[r["key"]] for r in base["decisions"] if r["key"] not in cohort))
    check(all(all(row[k] == val for k, val in by_key[row["key"]].items()) for row in ledger))
    diff = load(folder / "edges.json")
    check(set(map(tuple, diff["added"])) == pairs(view) - pairs(base))
    check(set(map(tuple, diff["removed"])) == pairs(base) - pairs(view))
    links = defaultdict(set)
    for e in view["edges"]:
        if e["kind"] not in ("supports", "uses_definition", "depends_on"):
            continue
        start, end = e["from"], e["to"]
        check(("in", start, e) in reader.links[end] and ("out", end, e) in reader.links[start])
        if e["kind"] != "supports":
            continue
        links[start].add(end)
        if e.get("basis") in ("definition", "direct", "inherited"):
            check(e["scope"] == start and e["revision"] == view["documents"][e["key"]]["revision"])
    for row in ledger:
        check(set(row["targets"]) == links[row["instance"]])
        proof = reader.reopen(row["instance"])["originals"][0]
        check(parse(proof["text"].encode())[row["pointer"][1:]] == row["statement"])
    return delta, links


def check_instances(reader, folder, links):
    items = [parse(line) for line in (folder / "instances.jsonl").read_bytes().splitlines()]
    check(len(items) == len({r["instance"] for r in items}) == 9969)
    tests = {"Night caps act as lives for stage retries.": ["retry.stock"],
             "Death restarts from last checkpoint.": ["save.restore"],
             "Checkpoint beds respawn Tim mid-stage.": ["save.mark", "save.restore"],
             "Safe rooms save and heal between tense zones.": ["resource.refill", "save.mark"],
             "Duck speed increases in later rounds.": [],
             "Contact with enemies or hazards costs a life; no health bar.": ["retry.stock"],
             "Low TTK raises stakes on mistakes.": [],
             "40 winks per stage gate completion and world progress.": ["progress.gate"],
             "Story bosses gate new regions or abilities.": ["progress.gate"]}
    hits = {}
    cache = {}
    for row in items:
        ref, text = row["instance"], row["expression"]
        check(links[ref] == set(row["targets"]) and row["reason"])
        if row["key"] not in cache:
            original = reader.reopen(ref)["originals"][0]
            check(original["key"] == row["key"])
            cache[row["key"]] = parse(original["text"].encode())
        check(cache[row["key"]]["mechanics"][int(row["pointer"].split("/")[2])]["expression"] == text)
        if row["basis"] == "inherited":
            check(inheritance(text, reader.nodes[row["definition"]]["summary"]))
            check(links[ref] == links[row["definition"]])
        if text in tests:
            check(sorted(reader.nodes[r]["id"] for r in links[ref]) == tests[text])
            hits[text] = row
    check(hits.keys() == tests.keys())
    return hits


def page(reader, links):
    reverse = defaultdict(set)
    for start, ends in links.items():
        for end in ends:
            reverse[end].add(start)
    for direction, groups in (("in", reverse), ("out", links)):
        for ref, targets in groups.items():
            if not targets:
                continue
            results = []
            for offset in range(0, len(targets), 512):
                item = dict(command="relations", id="graph", ref=ref, direction=direction,
                            kind="supports", offset=offset, limit=512)
                answer = reader.one(item)
                check(answer["status"] == "ok" and answer["total"] == len(targets))
                results.extend(e["node"]["ref"] for e in answer["edges"])
            check(set(results) == targets and len(results) == len(targets))
    return dict(forward=sum(map(len, links.values())), reverse=sum(map(len, reverse.values())),
                widest=max(map(len, reverse.values())))


def probes(root, receipt, header, reader):
    queries = [
        ("Checkpoint recording", "L1", "C"), ("保存检查点", "L1", "D"),
        ("保存检查点", "L2", "D"), ("保存检查点", "L2", "C"),
        ("Origami gravity zqv torque alphabet", "L1", "D"),
        ("背包满时不入包", "L2", "D"), ("背包满时销毁", "L2", "D"), ("背包已满", "L2", "D"),
        ("Conditional unlock", "L2", "D"), ("限时分类", "L1", "D"),
        ("Origami zqv torque alphabet", "L1", "D")
    ]
    items = [dict(id=str(i), command="query", text=q, level=l, profile=p, limit=3)
             for i, (q, l, p) in enumerate(queries)]
    items.extend([dict(command="relations", ref="definition.g:mid-level-checkpoint@0.1.0",
                       direction="out", kind="supports", id="forward"),
                  dict(command="relations", ref="save.mark@0.1.0", direction="in", kind="supports",
                       id="reverse", limit=512),
                  dict(command="query", text="", id="invalid")])
    payload = dict(header, items=items)
    actual = run(root, receipt, payload)["items"]
    for request, result in zip(items, actual, strict=True):
        single = reader.run(dict(header, **request))
        check(all(single[k] == val for k, val in result.items()))
    check(all(r["matches"][0]["node"]["id"] == "save.mark" for r in actual[:2]))
    check(actual[2]["total"] > 3 and actual[3]["total"] == actual[10]["total"] == 0)
    check(actual[4]["comparison"] == "related" and actual[4]["matches"][0]["node"]["id"] == "motion.gravity")
    check([row["comparison"] for row in actual[5:8]] == ["equivalent", "equivalent", "insufficient"])
    check(actual[8]["total"] > len(actual[8]["matches"]) == 3)
    if receipt["mode"] == "evaluation":
        check(actual[9]["total"] == 0)
    check(actual[-1]["status"] == "invalid_request" and actual[-3]["total"] == 2)
    check(any(e["from"] == items[-3]["ref"] for e in actual[-2]["edges"]))
    return dict(request=payload, expected=actual)


def continuity(reader, base, folder, header, root, receipt):
    old_refs = [r for r, n in base["nodes"].items() if n.get("origin") == "preserved"]
    author = receipt["mode"] == "author"
    check(len(old_refs) == (6 if author else 5))
    old_pin, = [p for p in load(PREV / "receipts.json") if p["mode"] == receipt["mode"]]
    items = [dict(id=str(i), command="open", ref=r) for i, r in enumerate(old_refs)]
    with TemporaryDirectory(dir=OUT) as temp, ZipFile(OLD / receipt["mode"] / "bundle.zip") as archive:
        for name in ("view.json", "reader.py", "reader21.py"):
            archive.extract(name, temp)
        for ref in old_refs:
            for key in base["nodes"][ref]["parents"]:
                archive.extract("objects/" + base["documents"][key]["sha256"], temp)
        request = dict(header, snapshot_id=base["snapshot_id"], items=items)
        raw = subprocess.check_output([sys.executable, "-I", "-B", "reader21.py", "--mode", receipt["mode"],
                                       "--view-sha256", old_pin["view_sha256"]], input=canonical(request),
                                      cwd=temp, timeout=90)
        opened = parse(raw)["items"]
        for item, ref in zip(opened, old_refs, strict=True):
            now = reader.reopen(ref)
            check(item["status"] == now["status"] == "ok" and item["originals"] == now["originals"])
            check(item["node"]["sha256"] == now["node"]["sha256"])
    expected = {"atom_active_frames": {"combat.active", "combat.hit"},
                "atom_attack_cooldown": {"time.cooldown", "economy.pool"},
                "combo_boss": {"combat.target", "motion.route", "time.cooldown", "combat.stun"}}
    examples = {}
    for name, targets in expected.items():
        ref = "task." + name + "@0.2.0"
        linked = reader.describe(ref)["linked"]
        check({reader.nodes[t]["id"] for t in linked if reader.nodes[t]["level"] == "L1"} == targets)
        examples[name] = {t: reader.nodes[t]["pointer"] for t in linked if reader.nodes[t]["level"] == "L3"}
        check(examples[name])
    aliases = ["input.expiry", "分类超时判定", "限时双向归类", "Timed binary sorting"]
    queries = [dict(id=str(i), command="query", level="L1", text=text) for i, text in enumerate(aliases)]
    answers = run(root, receipt, dict(header, items=queries))["items"]
    check(all((r["total"] > 0) == author for r in answers))
    check(reader.one(dict(command="open", ref="save.mark@0.1.0", id="new"))["status"] == "ok")
    summary = dict(preserved=old_refs, task_rules=examples, alias_counts=[r["total"] for r in answers])
    store(folder / "continuity.json", summary)


def smoke(receipt):
    mode = receipt["mode"]
    folder = OUT / mode
    base, _ = parent(mode)
    bundle = folder / "bundle.zip"
    check(digest(bundle.read_bytes()) == receipt["zip_sha256"] and load(folder / "receipt.json") == receipt)
    with TemporaryDirectory(dir=OUT) as tmp, ZipFile(bundle) as archive:
        root = Path(tmp)
        view = check_archive(folder, archive, receipt, base)
        archive.extractall(root)
        reader = ScopedReader(view, root)
        report = previous.audit_rows(reader, receipt)
        report["delta"], links = check_graph(reader, folder, base)
        report["counterexamples"] = check_instances(reader, folder, links)
        report["pages"] = page(reader, links)
        header = dict(schema=REQUEST, mode=mode, snapshot_id=receipt["snapshot_id"],
                      filter_sha256=receipt["filter_sha256"])
        print(mode, report["pages"], flush=True)
        continuity(reader, base, folder, header, root, receipt)
        probes_result = probes(root, receipt, header, reader)
        store(folder / "smoke.request.json", probes_result["request"])
        store(folder / "smoke.expected.json", probes_result["expected"])
        report["isolation"] = previous.isolation(root, receipt, header)
        if mode == "evaluation":
            report["pairs"] = previous.bilingual(root, receipt, header)
            report["capability_pairs"] = previous.capability_pairs(root, receipt, header)
            report["scopes"] = previous.scopes(root)
        store(folder / "verified.json", report)
        print(mode, "ok", report["documents"], report["rule_refs"], flush=True)


if __name__ == "__main__":
    pins = load(HERE / "receipts.json")
    check(pins == load(OUT / "receipts.json") and [p["mode"] for p in pins] == ["author", "evaluation"])
    previous.run = run
    previous.OUT = OUT
    for pin in pins:
        smoke(pin)
