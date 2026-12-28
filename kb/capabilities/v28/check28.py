"""Paired history, literal claims, mode closure and behavioral probes. ADR-0044/0045."""
from pathlib import Path
import sys

from build28 import HERE, OUT, RELEASES, canonical, check, digest, load, parent, parse
from build25 import excerpt
from links28 import EXTERNAL, declarations
from extract28 import records
sys.path.insert(0, str(HERE.parent / "v27"))
from check27 import verified, run, paraphrases, labels, cases, scenarios, Examples, project, assess


def query(texts):
    return [dict(command="query", id=str(i), text=text, limit=10, level="L2", profile="D")
            for i, text in enumerate(texts)]


def rejects(callback, *args):
    try:
        callback(*args)
    except ValueError:
        return
    raise AssertionError("invalid evidence accepted")


def fault_injection(view, files):
    key, = view["nodes"]["definition.o:sync_window@0.1.0"]["parents"]
    doc = view["documents"][key]
    path = "objects/" + doc["sha256"]
    rejects(declarations, view, dict(files, **{path: files[path] + b"!"}))
    for change in ({"type": "unspecified"}, {"target": "missing"},
                   {"target": "rhythm.sync_window"}, {"reason": ""}):
        obj = parse(files[path])
        if change.get("target") == "rhythm.sync_window":
            change["target"] = obj["id"]
        obj["relationships"][0].update(change)
        raw = canonical(obj)
        docs = dict(view["documents"], **{key: dict(doc, sha256=digest(raw))})
        rejects(declarations, dict(view, documents=docs), dict(files, **{"objects/" + digest(raw): raw}))


def trace(view, files, base, examples):
    nodes, edges = view["nodes"], view["edges"]
    mode = view["mode"]
    check(all(nodes[k] == n for k, n in base["nodes"].items()))
    check(edges[:len(base["edges"])] == base["edges"])
    for field in ("sources", "documents", "decisions", "changes", "filter_sha256", "mode"):
        check(view[field] == base[field])
    # Reconstruct raw pointers independently. A correct total is insufficient.
    lookup = {n["original"]: k for k, n in nodes.items() if k.startswith("definition.o:")}
    internal = set(lookup.values())
    actual = [e for e in edges if e["from"] in internal and e["to"] in internal]
    indexed = {(e["from"], e["pointer"]): e for e in actual}
    check(len(indexed) == len(actual) == 532)
    outside = set()
    for origin, ref in lookup.items():
        key, = nodes[ref]["parents"]
        data = files["objects/" + view["documents"][key]["sha256"]]
        for i, raw in enumerate(parse(data).get("relationships", [])):
            dest = raw["target"]
            if dest not in lookup:
                outside.add((origin, dest, raw["type"]))
                continue
            edge = indexed.pop((ref, f"/relationships/{i}"))
            check(edge["to"] == lookup[dest] and edge["key"] == key)
            check(edge["basis"] == "OGM {} ({}, advisory): {}".format(raw["type"], raw["strength"], raw["reason"]))
            expected = {"soft_conflicts_with": "related", "conflicts_with": "conflicts",
                        "requires": "prerequisites", "supports": "synergies", "enhances": "synergies"}
            check(edge["kind"] == expected.get(raw["type"], "related"))
    check(not indexed and outside == EXTERNAL)

    extra = set(nodes) - base["nodes"].keys()
    definitions = {k for k in extra if nodes[k]["level"] == "L2"}
    claims = extra - definitions
    check(len(definitions) == (11 if mode == "author" else 1))
    check(len(claims) == (31 if mode == "author" else 3))
    seen = set()
    for ref in extra:
        item = nodes[ref]
        key = item["parents"][0]
        doc = view["documents"][key]
        check(doc["source"] in {"ogm", "glb", "a2z"})
        check((item["pointer"], item["quote"]) == excerpt(files, doc, item["pointer"].replace("L", "")))
        if ref in definitions:
            check(examples.lookup(ref)["status"] == "ok" and item["review_notes"])
            details = {e["to"] for e in edges if e["from"] == ref and e["kind"] == "detail"}
            check(details and details <= claims and not seen.intersection(details))
            seen |= details
        else:
            check(item["level"] == "L3" and item["review"] == "checked")
    check(seen == claims)
    # Independent review anchors from the second-stage literal excerpts.
    # Updating archive receipts alone cannot authorize a different source.
    anchors = load(HERE / (mode + "-anchors.json"))
    check(set(anchors) == extra)
    for ref, expected in anchors.items():
        node = nodes[ref]
        check(node["sha256"] == expected)
        if ref in claims:
            slug = node["id"].split(".")[2]
            check(any(e["from"] == f"definition.c:{slug}@0.1.0" and e["kind"] == "detail" and
                      e["to"] == ref and e["pointer"] == node["pointer"] and e["key"] == node["parents"][0]
                      for e in edges))
        else:
            kind = "insufficient" if node["id"] in {"definition.c:history", "definition.c:merge"} else "different"
            check(examples.lookup(ref)["counterexamples"][0]["kind"] == kind)
    if mode == "evaluation":
        check(set(view["sources"]) == {"ogm", "gdi", "glb", "genres"})
        for name, *row in records("author"):
            check(("definition.c:" + name + "@0.1.0") not in nodes)
            for value in (row[0], row[1], row[-1]):
                check(all(value.encode() not in files[file] for file in ("view.json", "ranking.py", "counterexamples.json")))
        for line in (HERE / "author-rules.psv").read_text("utf8").splitlines():
            check(repr(line)[1:-1].encode() not in files["ranking.py"])
    return definitions


def behavior(files, pin, definitions):
    suite = []
    for key, label, yes, no, alt in list(records("regression"))[1:]:
        ref = f"definition.c:{key}@0.1.0"
        for text, positive in [(yes, True), (no, False), (alt, True), ("禁止" + yes, False),
                               ("设计反例：" + alt, False), (alt + "？", False)]:
            suite.append((label, text, ref if positive and ref in definitions else None, [1]))
    sale = "definition.c:resale@0.1.0"
    for text, expected, lines in [
        ("出售旧塔\n该物品按原价返还金币", sale, [1, 2]),
        ("出售旧塔\n\n该物品按原价返还金币", None, []),
        ("出售旧塔\u2028\u2028该物品按原价返还金币", None, []),
        ("出售旧塔，另一座建筑按原价返还金币", None, []),
        ("出售旧塔。修理费按原价返还", None, []),
        ("出售旧塔。\n该物品按原价返还金币", sale, [1, 2]),
        ("出售炮塔按原价返还，保留冷却时间", sale, [1]),
        ("出售旧塔不按原价返还", None, []),
        ("出售旧塔，按原价不返还金币", None, []),
        ("出售旧塔，修理费按原价返还", None, []),
        ("出售旧塔\n该物品不返还任何原价款", None, []),
        ("出售旧塔\n回到商店时按原价返还押金", None, []),
        ("出售旧塔\n该物品仅在撤销订单时按原价返还", None, []),
        ("出售旧塔|按原价返还", None, []),
        ("时间差在窗口内仍未命中", None, []),
        ("时间差在判定窗口内未命中", None, []),
        ("时间差在命中窗口内未命中", None, []),
        ("失焦暂停。回焦后另一人松键", None, []),
        ("确认线索后不可询问，每次消耗时间", None, []),
        ("缺件则拒绝，日期不匹配则退回", None, []),
        ("出售旧塔按原价返还金币的规则已废止", None, []),
        ("两条口信始终可选，先送顺序不决定是否签发许可", None, []),
        ("出售旧塔\n该物品损毁时按原价返还", None, []),
        ("出售旧塔", None, []), ("该物品按原价返还金币", None, []),
        ("出售旧塔按原价返还金币\n该物品不允许出售", sale, [1]),
        ("出售旧塔\n该物品不返还原价", None, []),
        ("Sell an item and refund half its original price", sale, [1]),
        ("Never sell an item and refund its original price", None, []),
        ("出售旧塔按原价返还金币\n出售旧塔按原价返还金币", sale, [1]),
    ]:
        suite.append(("scope", text, expected, lines))
    answers = run(files, pin, query([s[1] for s in suite]))
    for (label, text, ref, lines), item in zip(suite, answers, strict=True):
        got = [(i, a) for i, a in enumerate(item["matches"], 1) if a["node"]["ref"] in definitions]
        if [a["node"]["ref"] for _, a in got] != ([ref] if ref else []):
            raise ValueError((label, text, ref, [m["node"]["ref"] for _, m in got]))
        for rank, match in got:
            proof = match["comparison"]
            check(rank <= 3 and proof["strength"] == "strong" and proof["basis"] == "behavior")
            check(proof["relation"] == "related" and proof["candidate_only"] and proof["lines"] == lines)
            check(len(proof["signals"]) >= 2 and all(word in text for word in proof["signals"]))
            check(match["node"]["review_notes"][0] in proof["reason"])
            if label in {"09B", "10B"}:
                check("unverified" in proof["reason"])
    print(pin["mode"], "composite and boundary checks", len(suite), flush=True)
    return len(suite)


def regression(home, mode):
    pins = load(HERE / "receipts.json" if (HERE / "receipts.json").exists() else OUT / "receipts.json")
    pin, = [p for p in pins if p["mode"] == mode]
    files, view = verified(home / mode, pin)
    old, original = parent(mode)
    base = parse(original["view.json"])
    check(old["zip_sha256"] == pin["parent_zip_sha256"] and pin["baseline"] == old["snapshot_id"])
    check(set(files) == set(original))
    check({n for n in files if files[n] != original[n]} ==
          {"ranking.py", "reader25.py", "view.json", "counterexamples.json"})
    check(digest(files["contrast.py"]) == pin["reader_sha256"])
    reader = Examples(home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    fault_injection(view, files)
    rejects(Examples, home / mode, pin["receipt_sha256"], mode, old["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], "")
    rejects(Examples, home / mode, pin["receipt_sha256"], "author" if mode == "evaluation" else "evaluation",
            pin["snapshot_id"], pin["filter_sha256"])
    definitions = trace(view, files, base, reader)
    new_count = behavior(files, pin, definitions)
    prior = labels() + cases(mode)
    probes = scenarios(reader)
    queries = query([r["text"] for r in prior + probes])
    for item, record in zip(queries, prior + probes, strict=True):
        item["id"] = record["id"]
    before = run(original, old, queries)
    after = run(files, pin, queries)
    # New detail links are visible via open/relations. Compare legacy rankings
    # and proofs while accounting separately for appended evidence.
    changed = []
    for q, b, a in zip(prior + probes, before, after, strict=True):
        for item in a["matches"]:
            item["node"]["linked"] = [e for e in item["node"]["linked"]
                                       if not e.startswith("claim.combo.")]
        if b != a:
            changed.append(q["id"])
    both = {which: [project(i) for i in answers[:len(prior)]]
            for which, answers in (("v23", before), ("v24", after))}
    report = assess(prior, both)
    print(mode, "paired", len(queries), "changed", changed[:20], "inherited issues",
          len(report["issues"]), flush=True)
    check(not changed)
    return dict(probes=paraphrases(view, files, pin), snapshot=pin["snapshot_id"], zip_sha256=pin["zip_sha256"],
                paired=len(queries), differences=changed, totals=report["totals"], composite=new_count,
                existing_issues=report["issues"], counterexamples=len(probes))


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    report = {mode: regression(folder, mode) for mode in ("evaluation", "author")}
    print(canonical(report).decode("utf8"))
