"""Trusted offline build of independent capability bundles (ADR-0039/0040)."""
from collections import Counter
from pathlib import Path
import sys
from tempfile import TemporaryDirectory, mkdtemp
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from derive import Graph, SPIRE, BIN, short_key, ref
from layers import documents, presets
from reader import REQUEST, MAX_RELATIONS, Reader, canonical, check, digest, fingerprint, parse

HERE = Path(__file__).resolve().parent
KB = HERE.parent
WORK = KB.parent / "artifacts/kb"
VAULT = WORK / "gdd-v1/verified"
FROZEN = KB / "gdd/frozen"
OUT = WORK / "capability-v2"
STAGES = ("sample", "catalog", "full")

sys.path[:0] = [str(KB / "gdd"), str(KB / "tool")]
from projection import project
from local_kb.catalog import load_catalog
from local_kb.kinds.capability import validate as validate_capability


def load(path):
    return parse(path.read_bytes())


def write(path, value):
    path.write_bytes(canonical(value) + b"\n")


def inputs():
    pin = load(FROZEN / "retrieval.json")
    for f, k in ((VAULT / "lock.json", "lock"), (FROZEN / "records.jsonl", "records"),
                 (FROZEN / "exclude-bin-bit.json", "policy")):
        check(digest(f.read_bytes()) == pin[k + "_sha256"])
    lock = load(FROZEN / "lock.json")
    check(lock == load(VAULT / "lock.json"))
    inventory = load(VAULT / "inventory.json")
    records = (FROZEN / "records.jsonl").read_bytes().splitlines()
    for raw, row in zip(records, inventory, strict=True):
        record = parse(raw)
        check(record == {k: row[k] for k in record})
    policy = dict(load(FROZEN / "exclude-bin-bit.json"), tasks=[], sources=["a2z"])
    catalog = load_catalog(KB, lock["snapshot_id"])
    check(catalog["catalog_version"] == lock["catalog_version"])
    legacy = {r["ref"]: r for r in catalog["entries"] if r["kind"] == "capability"}
    check(len(legacy) == 6)
    return inventory, lock, policy, legacy


def subset(selected, stage):
    if stage == "full":
        return selected
    if stage == "catalog":
        return [r for r in selected if r["source"] in ("gdi", "ogm") or r["kind"] == "capability"
                or r["key"] == BIN]
    slugs = {m["mechanic_slug"] for m in load(VAULT / "objects" / next(
        r["sha256"] for r in selected if r["key"] == SPIRE))["mechanics"]}
    keys = {"gdi:mechanics/" + slug for slug in slugs} | {SPIRE, BIN}
    return [r for r in selected if r["key"] in keys or r["kind"] == "capability"
            or short_key(r["key"]) in ("o:relic_synergy", "o:timed_challenge", "o:inventory_limit")]


def derive(selected, stage, mode, policy, lock, legacy):
    selected = subset(selected, stage)
    docs, texts = {}, {}
    for r in selected:
        key = r["key"]
        raw = (VAULT / "objects" / r["sha256"]).read_bytes()
        check(key not in docs and digest(raw) == r["sha256"])
        docs[key] = {k: r[k] for k in ("key", "locator", "revision", "sha256", "source")}
        texts[key] = raw.decode("utf-8")
    sources = {d["source"]: lock["sources"][d["source"]] for d in docs.values()}
    check(mode != "evaluation" or "a2z" not in sources)
    g = Graph(docs, texts, sources, legacy)
    g.historical()
    g.candidates(validate_capability)
    g.catalog()
    g.maps()
    g.materials(selected)
    documents(g)
    presets(g)
    metadata = dict(mode=mode, stage=stage, catalog_version="2026.12.1",
                    baseline=lock["snapshot_id"], filter_sha256=fingerprint(
                        [mode, stage, lock["inventory_sha256"], policy]))
    return g.finish(metadata)


def verify_l1(view, ledger):
    # The ledger is version-controlled, independent of generated receipts.
    for key, node in view["nodes"].items():
        if node["level"] != "L1":
            continue
        sha = fingerprint({k: v for k, v in node.items() if k != "sha256"})
        if not (sha == node["sha256"] == ledger.get(key)):
            raise ValueError("Unregistered or changed L1 version: " + key)


def audit(view):
    nodes = list(view["nodes"].values())
    caps = [n for n in nodes if n["level"] == "L1"]
    maps = [n for n in nodes if n["level"] == "L2" and "map" in n]
    deps = [e for e in view["edges"] if e["kind"] == "depends_on"]
    decisions = view["decisions"]
    stats = dict(levels=Counter(n["level"] for n in nodes),
                 documents=Counter(d["source"] for d in view["documents"].values()),
                 lifecycle={s: sum(c["lifecycle"] == s for c in caps)
                            for s in ("candidate", "published", "retired")},
                 bilingual=sum(bool(c.get("translations")) for c in caps),
                 maps=Counter(dict((n["map"], n["quality"]) for n in maps).values()),
                 map_types=Counter(dict((n["map"], n["map_type"]) for n in maps).values()),
                 references=Counter(n["quality"] for n in maps),
                 slugs=len({n["mechanic_slug"] for n in maps}),
                 dependencies=Counter(e["quality"] for e in deps),
                 dependent_maps=len({e["map"] for e in deps}),
                 decisions={s: Counter(d["decision"] for d in decisions if d["key"].startswith(s + ":"))
                            for s in ("gdi", "ogm")},
                 tasks=Counter(n["category"] for n in nodes if n["id"].startswith("task.")),
                 manuscripts=sum(n["id"].startswith("gdd.") for n in nodes),
                 genres=sum(n["id"].startswith("genre.") for n in nodes))
    degrees = Counter(e[side] for e in view["edges"] for side in ("from", "to"))
    incoming = Counter(e["to"] for e in view["edges"] if e["kind"] == "supports")
    stats.update(max_supports=max(incoming.values(), default=0), max_degree=max(degrees.values(), default=0))
    check(stats["max_supports"] <= MAX_RELATIONS and stats["max_degree"] <= 2 * MAX_RELATIONS)
    if view["stage"] != "sample":
        check([sum(stats["decisions"][s].values()) for s in ("gdi", "ogm")] == [248, 223])
        check((len(maps), len(deps), stats["slugs"], stats["dependent_maps"]) == (9969, 8095, 168, 836))
        check(stats["maps"] == {"curated": 155, "template": 1246})
        check(stats["map_types"] == {"game": 1373, "genre": 28})
    if view["stage"] == "full":
        manuscripts = {n["scope"] for n in nodes if n["id"].startswith("gdd.")}
        grouped = {view["nodes"][e["from"]]["scope"] for e in view["edges"] if e["kind"] == "contains"}
        check(grouped == manuscripts and len(grouped) == stats["manuscripts"])
        check(bool([n for n in nodes if n["id"].startswith("group.")]) == bool(grouped))
        stats["grouped_manuscripts"] = len(grouped)
        check(stats["tasks"] == {"atom": 21, "combo": 28, "repo": 23})
        check(stats["genres"] == 134 and stats["manuscripts"] == (100 if view["mode"] == "author" else 0))
    return stats


def example(view):
    request = {k: view[k] for k in ("mode", "snapshot_id", "filter_sha256")}
    return dict(request, schema=REQUEST, items=[
        dict(id="zh", command="query", text="\u624b\u724c\u7ba1\u7406", level="L1"),
        dict(id="en", command="query", text="Hand management", level="L1"),
        dict(id="graph", command="relations", direction="out", kind="depends_on",
             ref=ref("map.slay-the-spire/deck-composition-roguelike")),
        dict(id="ogm", command="query", level="L1", text="Relic synergy", source="ogm"),
        dict(id="pin", command="open", ref=ref("card.hand")),
        dict(id="isolation", command="open", ref=ref("input.sort_side"))])


def bundle(view, dest):
    dest.mkdir(parents=True, exist_ok=True)
    raw = canonical(view)
    archive = dest / "bundle.zip"
    files = {"view.json": raw, "reader.py": (HERE / "reader.py").read_bytes()}
    for source, s in view["sources"].items():
        notice = (VAULT / "licenses" / source).read_bytes()
        check(digest(notice) == s["notice_sha256"])
        files["LICENSE-" + source] = notice
    for doc in view["documents"].values():
        sha = doc["sha256"]
        data = (VAULT / "objects" / sha).read_bytes()
        check(digest(data) == sha)
        files["objects/" + sha] = data
    with ZipFile(archive, "x") as z:
        for name in sorted(files):
            z.writestr(ZipInfo(name), files[name], compress_type=ZIP_DEFLATED)
    with ZipFile(archive) as z:
        check(z.testzip() is None and set(z.namelist()) == set(files))
        check(all(z.read(name) == data for name, data in files.items()))
    receipt = {k: view[k] for k in ("mode", "stage", "snapshot_id", "catalog_version", "filter_sha256")}
    receipt.update(zip_sha256=digest(archive.read_bytes()), view_sha256=digest(raw),
                   stats=audit(view), sources=view["sources"])
    request = example(view)
    reader = Reader(view, VAULT)
    answer = reader.run(request)
    bilingual = []
    for key in view["changes"]["added"]:
        row = view["nodes"][key]
        for term in (row["title"], row["translations"][0]):
            hits = reader.one(dict(id="coverage", command="query", level="L1", text=term, limit=50))
            check(key in {h["node"]["ref"] for h in hits["matches"]})
        bilingual.append(key)
    check(len(bilingual) == receipt["stats"]["bilingual"])
    check([i["status"] for i in answer["items"]] ==
          ["hit", "hit", "ok", "hit", "ok", "ok" if view["mode"] == "author" else "id_missing"])
    write(dest / "receipt.json", receipt)
    write(dest / "request.json", request)
    write(dest / "expected.json", answer)
    write(dest / "changes.json", view["changes"])
    write(dest / "bilingual.json", bilingual)
    write(dest / "pending.json", [d for d in view["decisions"] if d["decision"] == "pending"])
    write(dest / "decisions.json", view["decisions"])
    return receipt


def prepare(root):
    rows, lock, policy, legacy = inputs()
    ledger = load(HERE / "l1-ledger.json")
    write(root / "policy.json", policy)
    check(load(root / "policy.json") == policy)
    receipts = []
    for stage in STAGES:
        for mode in ("author", "evaluation"):
            active = policy if mode == "evaluation" else None
            selected, _ = project(rows, lock, mode, active)
            view = derive(selected, stage, mode, active, lock, legacy)
            verify_l1(view, ledger)
            info = bundle(view, root / stage / mode)
            print(stage, mode, info["snapshot_id"], info["zip_sha256"], flush=True)
            receipts.append(info)
    # Do not replace a frozen delivery with a different view or executable.
    check(receipts == load(HERE / "receipts.json"))
    write(root / "receipts.json", receipts)
    scoring = load(FROZEN / "scoring.receipt.json")
    check(digest((WORK / "gdd-v1/bundles/scoring.zip").read_bytes()) == scoring["zip_sha256"])
    print("scoring (separate)", scoring["zip_sha256"])


def activate(root, out):
    # Only managed outputs are moved. Keep logs and other users' files in place.
    names = (*STAGES, "policy.json", "receipts.json")
    out.mkdir(parents=True, exist_ok=True)
    old = [name for name in (*names, "paired-replay.json") if (out / name).exists()]
    if old:
        history = out / "history"
        history.mkdir(exist_ok=True)
        archive = Path(mkdtemp(dir=history, prefix="delivery-"))
    moved, installed = [], []
    try:
        for name in old:
            (out / name).rename(archive / name)
            moved.append(name)
        for name in names:
            (root / name).rename(out / name)
            installed.append(name)
    except OSError:
        for name in reversed(installed):
            (out / name).rename(root / name)
        for name in reversed(moved):
            (archive / name).rename(out / name)
        raise
    if old:
        print("archived", archive)


def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent, prefix="capability-staging-") as tmp:
        root = Path(tmp)
        prepare(root)
        activate(root, OUT)


if __name__ == "__main__":
    build()
