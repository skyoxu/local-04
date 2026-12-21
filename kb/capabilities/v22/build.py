"""Deterministic full v2.2 releases on separate trusted source views. ADR-0042."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

from reader import canonical, check, digest, fingerprint, parse, validate
from review import HERE, KEYS, frozen, extend, decisions, instances

BASE = HERE.parent
PREV = BASE / "v21"
WORK = BASE.parents[1] / "artifacts/kb"
OLD = WORK / "capability-v2.1"
OUT = WORK / "capability-v2.2"
sys.path.insert(0, str(PREV))
from refine import load, store, stats


def metrics(view, baseline=False):
    nodes = view["nodes"]
    maps = {e["from"]: e["to"] for e in view["edges"] if e["kind"] == "uses_definition"}
    terms = set(maps.values())
    edges = [e for e in view["edges"] if e["kind"] == "supports"]
    supported = {e["from"] for e in edges}
    direct = {e["from"] for e in edges if e["from"] in maps and (baseline or e["basis"] == "direct")}
    inherited = {e["from"] for e in edges if e["from"] in maps and not baseline and e["basis"] == "inherited"}
    result = dict(definitions=[len(terms & supported), len(terms)], supports=len(edges))
    for source in ("gdi", "ogm"):
        defs = {r["instance"] for r in view["decisions"] if r["key"].startswith(source + ":")}
        result[source] = dict(linked=len(defs & supported), unlinked=len(defs - supported), total=len(defs))
    for name in ("all", "curated", "template", "maps"):
        refs = {r for r in maps if name in ("all", "maps") or nodes[r]["quality"] == name}
        def count(items):
            return len({nodes[r]["map"] if name == "maps" else r for r in refs & items})
        result[name] = dict(direct=count(direct), inherited=count(inherited), union=count(direct | inherited),
                            total=count(refs))
    result["bilingual"] = {lv: sum(bool(n.get("translations")) for n in nodes.values() if n["level"] == lv)
                           for lv in ("L0", "L1", "L2", "L3")}
    return result


def pairs(view):
    return {(e["from"], e["to"]) for e in view["edges"] if e["kind"] == "supports"}


def report(view, previous, before, ledger, logs):
    after = metrics(view)
    edges = pairs(view)
    classes = {s: Counter(r["decision"] for r in ledger if r["document"]["source"] == s)
               for s in ("gdi", "ogm")}
    check(len(edges) == after["supports"])
    return dict(before=previous, after=after, decisions=classes, key_sha256=KEYS,
                instances=Counter(r["basis"] for r in logs), total=len(ledger),
                new_terms=len(view["changes"]["added"]), preserved=len(view["changes"]["preserved"]),
                removed_edges=len(before - edges), added_edges=len(edges - before),
                retained_edges=len(edges & before),
                old_instances_changed=sum(bool(r["previous"]) and r["previous"] != r["targets"] for r in logs),
                corrections=sum(bool(set(r["previous"]) - set(r["targets"])) for r in logs),
                pending=[r["key"] for r in view["decisions"] if r["decision"] == "pending"])


def refine(view, archive, dest):
    previous, before = metrics(view, True), pairs(view)
    check(previous["definitions"] == [14, 168])
    for key, numerator, total in [("all", 564, 9969), ("curated", 128, 1516),
                                  ("template", 436, 8453), ("maps", 538, 1401)]:
        check(previous[key]["union"] == numerator and previous[key]["total"] == total)
    rows, anchors, cohort = frozen(view)
    refs = extend(view, anchors)
    ledger = decisions(view, rows, anchors, cohort, refs, archive)
    logs = instances(view, archive, refs, ledger)
    view["baseline"] = view.pop("snapshot_id")
    view["catalog_version"] = "2026.12.3"
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    delta = report(view, previous, before, ledger, logs)
    store(dest / "ledger.json", ledger)
    store(dest / "decisions.json", view["decisions"])
    store(dest / "delta.json", delta)
    store(dest / "terms.json", {ref: view["nodes"][ref] for ref in view["changes"]["added"]})
    store(dest / "edges.json", dict(added=sorted(pairs(view) - before), removed=sorted(before - pairs(view))))
    (dest / "instances.jsonl").write_bytes(b"".join(canonical(r) + b"\n" for r in logs))
    return delta


def parent(mode):
    pin, = [p for p in load(PREV / "receipts.json") if p["mode"] == mode]
    folder = OLD / mode
    bundle = folder / "bundle.zip"
    check(pin == load(folder / "receipt.json") and digest(bundle.read_bytes()) == pin["zip_sha256"])
    policy = load(BASE.parent / "releases/v2.0/policy.json") if mode == "evaluation" else None
    lock = load(BASE.parent / "gdd/frozen/lock.json")
    check(fingerprint([mode, "full", lock["inventory_sha256"], policy]) == pin["filter_sha256"])
    with ZipFile(bundle) as archive:
        raw = archive.read("view.json")
        check(digest(raw) == pin["view_sha256"])
        view = parse(raw)
        validate(view)
        for field in ("mode", "catalog_version", "snapshot_id", "filter_sha256", "sources"):
            check(view[field] == pin[field])
        if mode == "evaluation":
            check(policy["sources"] == ["a2z"] and "a2z" not in view["sources"])
        else:
            check(pin["snapshot_id"] == "kbc-dd83cc6af42017962e3613a5")
    return view, bundle


def build(mode, root):
    view, bundle = parent(mode)
    dest = root / mode
    dest.mkdir(parents=True)
    with ZipFile(bundle) as archive:
        delta = refine(view, archive, dest)
        files = {name: archive.read(name) for name in archive.namelist()
                 if name.startswith(("objects/", "LICENSE-")) or name == "scopes.py"}
    updated = canonical(view)
    files.update({"view.json": updated, "reader.py": (HERE / "reader.py").read_bytes(),
                  "reader22.py": (HERE / "reader22.py").read_bytes()})
    target = dest / "bundle.zip"
    with ZipFile(target, "x") as z:
        for name in sorted(files):
            z.writestr(ZipInfo(name), files[name], compress_type=ZIP_DEFLATED)
    audit = load(OLD / mode / "coverage.json")
    store(dest / "coverage.json", audit)
    receipt = {key: view[key] for key in ("snapshot_id", "catalog_version", "mode", "baseline", "filter_sha256")}
    receipt.update(zip_sha256=digest(target.read_bytes()), view_sha256=digest(updated),
                   stats=stats(view, audit), sources=view["sources"], material_keys_sha256=KEYS,
                   evidence={f.name: digest(f.read_bytes()) for f in dest.iterdir() if f != target})
    store(dest / "receipt.json", receipt)
    print(mode, receipt["snapshot_id"], delta["after"], flush=True)
    return receipt


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as temp:
        root = Path(temp) / "release"
        receipts = [build(mode, root) for mode in ("author", "evaluation")]
        if (HERE / "receipts.json").exists():
            check(receipts == load(HERE / "receipts.json"))
        store(root / "receipts.json", receipts)
        if not OUT.exists():
            root.rename(OUT)
        else:
            for path in root.rglob("*"):
                if path.is_file():
                    check(path.read_bytes() == (OUT / path.relative_to(root)).read_bytes())
