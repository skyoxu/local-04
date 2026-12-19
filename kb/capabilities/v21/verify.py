"""Run the incremental matrix against standalone ZIPs. ADR-0041."""
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from refine import HERE, BASE, OLD, OUT, load, store, stats
from reader import REQUEST, canonical, check, digest, fingerprint, parse, Reader


def run(root, receipt, payload, expected=0):
    cmd = [sys.executable, "-I", "-B", "reader21.py", "--mode", receipt["mode"],
           "--view-sha256", receipt["view_sha256"]]
    process = subprocess.run(cmd, cwd=root, input=canonical(payload), capture_output=True, timeout=120)
    check(process.returncode == expected and not process.stderr)
    return parse(process.stdout)


def validate_structure(archive, view, receipt):
    mode = receipt["mode"]
    pin, = [p for p in load(BASE / "receipts.json") if p["stage"] == "full" and p["mode"] == mode]
    prior = OLD / "full" / mode / "bundle.zip"
    check(digest(prior.read_bytes()) == pin["zip_sha256"])
    with ZipFile(prior) as original:
        base = parse(original.read("view.json"))
        check(view["baseline"] == base["snapshot_id"] and view["documents"] == base["documents"])
        check(set(archive.namelist()) == set(original.namelist()) | {"scopes.py", "reader21.py"})
        for name in original.namelist():
            if name != "view.json":
                check(original.read(name) == archive.read(name))
        for key, node in base["nodes"].items():
            if node["level"] in ("L0", "L1") or "map" in node and node["level"] == "L2":
                check(view["nodes"][key] == node)
        for kind in ("depends_on", "uses_definition"):
            check([e for e in view["edges"] if e["kind"] == kind] ==
                  [e for e in base["edges"] if e["kind"] == kind])
    check(len(archive.namelist()) == len(set(archive.namelist())))
    check(view["filter_sha256"] == pin["filter_sha256"] == receipt["filter_sha256"])
    for path in ("reader21.py", "scopes.py"):
        check(archive.read(path) == (HERE / path).read_bytes())
    if mode == "evaluation":
        policy = load(OLD / "policy.json")
        check(policy["sources"] == ["a2z"])
        check(fingerprint([mode, "full", policy["inventory_sha256"], policy]) == pin["filter_sha256"])
    if mode == "evaluation":
        for name in ("view.json", "reader.py", "reader21.py", "scopes.py"):
            data = archive.read(name)
            check(all(x.encode("utf8") not in data for x in
                      ("bin_bit", "input.sort_side", "input.timed_sort", "input.expiry", "Classification timeout")))
        check("a2z" not in view["sources"])


def audit_rows(reader, receipt):
    view, nodes = reader.view, reader.nodes
    audit = load(OUT / receipt["mode"] / "coverage.json")
    check(stats(view, audit) == receipt["stats"])
    parents = {e["to"] for e in view["edges"] if e["kind"] == "detail"}
    check(parents == {r for r, n in nodes.items() if n["level"] == "L3"})
    for name, item in audit.items():
        container = item["container"]
        check(nodes[container]["level"] == "material")
        links = {ref for _, ref, e in reader.links[container] if e["kind"] == "contains"}
        behaviors = {item["behavior"], *item.get("additional", [])}
        check(behaviors <= links)
        check(all(nodes[ref]["reason"] and nodes[ref]["level"] == "material" for ref in item["retained"]))
        check({r for b in behaviors for r in reader.associated[b] if nodes[r]["level"] == "L3"} == set(item["rules"]))
        if item["source"] == "a2z":
            check(item["rules"])
        for ref in behaviors | set(item["rules"]):
            row = nodes[ref]
            check(row["scope"] == name and row["level"] in ("L2", "L3"))
            raw = reader.reopen(ref)["originals"][0]["text"].splitlines()
            start, end = map(int, re.findall(r"\d+", row["pointer"]))
            quote = "\n".join(raw[start-1:end])
            check(row["quote"] == quote and any(l.strip() and not l.startswith("#") for l in quote.splitlines()))
            check(row["summary"] != row["quote"])
    for ref in parents:
        row = nodes[ref]
        check(row["review"] == "checked" and row["quote"] and row["summary"])
    check(not any(n["level"] in ("L2", "L3") and n["id"].startswith(("group.", "gdd.", "passage.", "rule."))
                  for n in nodes.values()))
    heading_errors = []
    for ref, node in nodes.items():
        if node["level"] not in ("L2", "L3"):
            continue
        text = node.get("quote", node["summary"])
        if not any(l.strip() and not l.startswith("#") for l in text.splitlines()):
            heading_errors.append(ref)
        if "quote" not in node and node["summary"].strip() == node["title"].strip():
            heading_errors.append(ref)
    check(not heading_errors)
    return dict(documents=len(audit), headings_misclassified=len(heading_errors), rule_refs=len(parents),
                reviewed_sections=Counter(n["review"] for n in nodes.values() if n["level"] == "material"
                                          and "review" in n))


def bilingual(root, receipt, header):
    cases = load(HERE / "cases.json")
    queries = []
    expected = []
    for i, (test, level, zh, en, ref, target) in enumerate(cases):
        for lang, text in (("zh", zh), ("en", en)):
            if not text:
                continue
            queries.append(dict(command="query", id=str(i) + lang, text=text, level=level, limit=10, profile="D"))
            expected.append((test, ref, target if lang == "zh" or test != "T04c" else "equivalent"))
    request = dict(header, items=queries)
    results = run(root, receipt, request)["items"]
    report = []
    for q, item, (test, ref, outcome) in zip(queries, results, expected, strict=True):
        check(q["id"] == item["id"] and q["limit"] == item["limit"])
        hits = {m["node"]["ref"]: m for m in item["matches"]}
        evidence = {}
        if not ref:
            check(item["status"] == outcome)
        else:
            check(ref in hits)
            match = hits[ref]
            node = match["node"]
            evidence = dict(comparison=match["comparison"], provenance=node["provenance"],
                            pointer=node.get("pointer", "/"), summary=node["summary"])
            if outcome == "identity":
                check(list(hits) == [ref] and node["version"] == "0.1.0")
            elif outcome == "general":
                check("task.atom_attack_cooldown@0.2.0" in hits)
                check("recharge interval" in node["summary"] and match["comparison"]["relation"] == "related")
            else:
                proof = match["comparison"]
                check(proof["relation"] == outcome and proof["pointer"] == "L26-L27")
                check("does not affect the other turrets" in proof["quote"])
                if outcome == "insufficient":
                    check(item["unresolved"] == "unknown")
        report.append(dict(test=test, query=q, expected=ref, outcome=outcome, status=item["status"],
                           actual=list(hits), evidence=evidence))
    store(OUT / "evaluation" / "paired.request.json", request)
    store(OUT / "evaluation" / "paired.expected.json", results)
    return report


def capability_pairs(root, receipt, header):
    pairs = load(BASE / "pairs.json")["pairs"]
    labels = load(HERE / "expected-l1.json")
    check(len(pairs) == len(labels))
    items, expected = [], {}
    for pair, label in zip(pairs, labels, strict=True):
        for text in pair:
            key = str(len(items))
            expected[key] = label
            items.append(dict(command="query", id=key, text=text, profile="D", level="L1", limit=10))
    response = run(root, receipt, dict(header, items=items))
    report = []
    for q, row in zip(items, response["items"], strict=True):
        check(row["id"] == q["id"] and row["text"] == q["text"])
        actual = [m["node"]["ref"] for m in row["matches"]]
        ref = expected[q["id"]]
        check(ref in actual)
        matched = next(m for m in row["matches"] if m["node"]["ref"] == ref)
        report.append(dict(query=q, expected=ref, actual=actual, status=row["status"],
                           proof=matched["node"]["provenance"]))
    return report


def isolation(root, receipt, header):
    author = receipt["mode"] == "author"
    keys = ["play.bin_bit", "claim.bin_bit.deadline", "claim.bin_bit.timeout", "claim.bin_bit.feedback",
            "claim.bin_bit.advance", "claim.bin_bit.priority"]
    refs = [k + "@0.2.0" for k in keys] + ["input.sort_side@0.1.0", "input.timed_sort@0.1.0"]
    items = [dict(id=str(i), command="open", ref=r) for i, r in enumerate(refs)]
    items += [dict(id="reverse", command="relations", ref=refs[-2], direction="in", kind="supports"),
              dict(id="query", command="query", text="bin_bit", level="L2"),
              dict(id="old", command="open", ref="gdd.bin_bit@0.1.0")]
    response = run(root, receipt, dict(header, items=items))
    opened = response["items"]
    check(opened[-1]["status"] == "id_missing")
    if author:
        check(all(r["status"] == "ok" for r in opened[:-2]))
        check([r["node"]["pointer"] for r in opened[:6]] ==
              ["L46-L57", "L48-L49", "L49-L50", "L51-L51", "L51-L51", "L55-L56"])
        check(opened[3]["node"]["summary"] != opened[4]["node"]["summary"])
        check("1.50 s" in opened[1]["node"]["summary"] and "0.12 s" in opened[3]["node"]["summary"])
        check(any(e["from"] == refs[0] for e in opened[-3]["edges"]))
    else:
        check(all(r["status"] == "id_missing" for r in opened[:-2]) and opened[-2]["status"] == "zero_hit")
        fail = run(root, receipt, dict(header, items=items, filter_sha256="0"*64), 6)
        check(fail["status"] == "isolation_failed" and "items" not in fail)
    if author:
        store(OUT / "author" / "granularity.request.json", dict(header, items=items))
        store(OUT / "author" / "granularity.expected.json",
              [{k: v for k, v in item.items() if k != "originals"} for item in opened])
    for wrong, code, status in [(dict(snapshot_id=receipt["baseline"]), 3, "snapshot_missing"),
                                (dict(filter_sha256=""), 6, "isolation_failed")]:
        failed = run(root, receipt, dict(header, **wrong, items=items), code)
        check(failed["status"] == status and "items" not in failed)
    return [r["status"] for r in opened]


def scopes(root):
    results = {}
    for name, case in load(HERE / "scenarios.json").items():
        def execute(payload):
            process = subprocess.run([sys.executable, "-I", "-B", "scopes.py"], cwd=root,
                                     input=canonical(payload), capture_output=True, check=True, timeout=10)
            return parse(process.stdout)
        answer = execute(case)
        check(answer == execute(dict(case, settings=case["settings"][::-1])))
        results[name] = answer
    return results


def smoke(receipt):
    mode = receipt["mode"]
    folder = OUT / mode
    bundle = folder / "bundle.zip"
    check(digest(bundle.read_bytes()) == receipt["zip_sha256"] and load(folder / "receipt.json") == receipt)
    with TemporaryDirectory(dir=OUT) as tmp, ZipFile(bundle) as archive:
        root = Path(tmp)
        raw = archive.read("view.json")
        check(digest(raw) == receipt["view_sha256"])
        view = parse(raw)
        validate_structure(archive, view, receipt)
        archive.extractall(root)
        reader = Reader(view, root)
        report = audit_rows(reader, receipt)
        header = dict(schema=REQUEST, mode=mode, snapshot_id=receipt["snapshot_id"],
                      filter_sha256=receipt["filter_sha256"])
        report["isolation"] = isolation(root, receipt, header)
        if mode == "evaluation":
            report["pairs"] = bilingual(root, receipt, header)
            report["capability_pairs"] = capability_pairs(root, receipt, header)
            report["scopes"] = scopes(root)
        store(folder / "verified.json", report)
        print(mode, "ok", report["documents"], report["rule_refs"], flush=True)


if __name__ == "__main__":
    pins = load(HERE / "receipts.json")
    check(pins == load(OUT / "receipts.json") and [p["mode"] for p in pins] == ["author", "evaluation"])
    for pin in pins:
        smoke(pin)
