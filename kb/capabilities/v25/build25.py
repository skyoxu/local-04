"""Build the v2.5 definition-only candidates from same-mode v2.4 archives. ADR-0045."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PREV = BASE / "v24"
sys.path.insert(0, str(PREV))
from release24 import OUT as OLD, load, store
from reader import canonical, check, digest, fingerprint, validate, parse

OUT = OLD.with_name("capability-v2.5")
VERSION = "2026.12.6"


def table(name):
    return [s.split("|") for s in (HERE / (name + ".psv")).read_text("utf-8").splitlines()]


def ident(short):
    return "definition." + short if ":" in short else short


def excerpt(files, doc, span):
    lo, hi = map(int, span.split("-"))
    lines = files["objects/" + doc["sha256"]].decode("utf-8-sig").splitlines()
    check(0 < lo <= hi <= len(lines))
    return f"L{lo}-L{hi}", "\n".join(lines[lo - 1:hi])


def parent(mode):
    pin, = [r for r in load(PREV / "receipts.json") if r["mode"] == mode]
    folder = OLD / mode
    archive = folder / "bundle.zip"
    check(pin == load(folder / "receipt.json") and digest(archive.read_bytes()) == pin["zip_sha256"])
    with ZipFile(archive) as src:
        files = {name: src.read(name) for name in src.namelist()}
        check(len(files) == len(src.namelist()))
    raw = files.pop("view.json")
    check(pin["view_sha256"] == digest(raw))
    view = parse(raw)
    validate(view)
    for field in ("mode", "snapshot_id", "filter_sha256", "sources", "retrieval"):
        check(view[field] == pin[field])
    expected = set(pin["retrieval"]) | {"scopes.py"}
    for source, desc in view["sources"].items():
        name = "LICENSE-" + source
        check(digest(files[name]) == desc["notice_sha256"])
        expected.add(name)
    for doc in view["documents"].values():
        name = "objects/" + doc["sha256"]
        check(digest(files[name]) == doc["sha256"])
        expected.add(name)
    check(set(files) == expected)
    for name, sha in pin["retrieval"].items():
        check(digest(files[name]) == sha)
    if mode == "evaluation":
        check(set(view["sources"]) == {"glb", "gdi", "ogm", "genres"})
    return pin, view, files


def patch_terms(view, ids, changes):
    mapping = {}
    for short, phrase, translation, near, _ in table("translations"):
        key = ident(short)
        old = ids[key]
        row = view["nodes"].pop(old)
        check(row["version"] == "0.1.0" and phrase not in row["aliases"] and translation not in row["translations"])
        row["version"] = "0.1.1"
        row["aliases"].append(phrase)
        row["translations"].append(translation)
        row.pop("sha256")
        row["sha256"] = fingerprint(row)
        new = ids[key] = mapping[old] = key + "@0.1.1"
        view["nodes"][new] = row
        changes.append(dict(kind="alias", before=old, after=new, near=ident(near),
                            reason=row["summary"], terms=[phrase, translation]))
    for edge in view["edges"]:
        for end in ("from", "to", "definition", "scope"):
            if end not in edge:
                continue
            edge[end] = mapping.get(edge[end], edge[end])
    for row in view["decisions"]:
        row["instance"] = mapping.get(row["instance"], row["instance"])
    for section in ("edges", "decisions", "nodes"):
        data = canonical(view[section])
        check(all(before.encode() not in data for before in mapping))


def add_edge(view, a, b, kind, key, pointer, why):
    check(a != b and not any(e["from"] == a and e["to"] == b and e["kind"] == kind for e in view["edges"]))
    view["edges"].append({"from": a, "to": b, "kind": kind, "key": key, "pointer": pointer, "basis": why})


def define(view, ids, changes, record, origin, pointer, quote):
    slug, _, _, title, zh, phrase, alias, summary, near, reason, caps, _ = record
    key = ident("c:" + slug)
    check(key not in ids and ident(near) in ids and quote and reason)
    ref = ids[key] = key + "@0.1.0"
    base = view["nodes"][origin]
    source, = base["parents"]
    row = dict(id=key, version="0.1.0", title=title, aliases=[phrase], translations=zh.split("/") + [alias],
               level="L2", parents=[source], pointer=pointer, quote=quote, summary=summary,
               scope=base["scope"], review_notes=[reason])
    row["sha256"] = fingerprint(row)
    view["nodes"][ref] = row
    add_edge(view, origin, ref, "uses_definition", source, pointer, reason)
    for cap in caps.split():
        if cap != "-":
            add_edge(view, ref, ids[cap], "supports", source, pointer, summary)
    changes.append(dict(kind="extract", before=origin, after=ref, near=ident(near), reason=reason,
                        pointer=pointer, retained=True, source=source))


def common(view, files, ids, changes):
    patch_terms(view, ids, changes)
    for record in table("behaviors"):
        source, span = record[1:3]
        origin = ids[ident(source) if ":" in source else "task." + source]
        key, = view["nodes"][origin]["parents"]
        pointer, quote = excerpt(files, view["documents"][key], span)
        define(view, ids, changes, record, origin, pointer, quote)
    for name, span, cap, why in table("links"):
        ref = ids["task." + name]
        key, = view["nodes"][ref]["parents"]
        pointer, _ = excerpt(files, view["documents"][key], span)
        add_edge(view, ref, ids[cap], "supports", key, pointer, why)
        changes.append(dict(kind="link", before=ref, after=ids[cap], reason=why, pointer=pointer, source=key))


def ledger(view, changes):
    tasks = dict(table("tasks"))
    check(len(tasks) == len(table("tasks")) == 72)
    check({"task." + name for name in tasks} ==
          {r["id"] for r in view["nodes"].values() if r["id"].startswith("task.")})
    associations = defaultdict(list)
    for edge in view["edges"]:
        if edge["kind"] in ("supports", "detail", "uses_definition"):
            associations[edge["from"]].append(edge["to"])
    notes = {r["instance"]: r["reason"] for r in view["decisions"]}
    records = {}
    for ref, row in view["nodes"].items():
        if row["level"] not in ("L0", "L1", "L2"):
            continue
        if "map" in row:
            category, why = "map", "Preserve contextual occurrence, not a new behavior."
        elif row["id"].startswith("task."):
            category, why = "task", tasks[row["id"][5:]]
        elif row["id"].startswith("play."):
            category, why = "play", "Keep project scope and original details."
        elif row["level"] == "L2":
            category = "variant" if ref.startswith("variant.") else "definition"
            why = notes.get(ref) or row.get("review_notes", [row["summary"]])[0]
        else:
            category, why = row["level"], "Preserve existing scope and version."
        records[ref] = dict(category=category, reason=why, parents=row["parents"], pointer=row.get("pointer", "/"),
                            sha256=row["sha256"], targets=associations[ref], title=row["title"])
    return dict(records=records, changes=changes, counts=Counter(r["category"] for r in records.values()),
                sources=view["sources"], documents=view["documents"], snapshot_id=view["snapshot_id"])


def convert(mode, extension=None):
    pin, view, files = parent(mode)
    ids = {row["id"]: ref for ref, row in view["nodes"].items()}
    changes = []
    common(view, files, ids, changes)
    check((mode == "author") == bool(extension))
    if extension:
        extension(view, files, ids, changes)
    for delta in changes:
        if "near" in delta:
            delta["near"] = ids[delta["near"]]
    old = files.pop("reader24.py")
    check(old.count(b"2026.12.5") == 1)
    files["reader25.py"] = old.replace(b"2026.12.5", VERSION.encode())
    view["retrieval"].pop("reader24.py")
    view["retrieval"]["reader25.py"] = digest(files["reader25.py"])
    view["catalog_version"] = VERSION
    view["baseline"] = view.pop("snapshot_id")
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    files["view.json"] = canonical(view)
    return pin, view, files, ledger(view, changes)


def archive(folder, files):
    with ZipFile(folder / "bundle.zip", "x") as output:
        for name, data in sorted(files.items()):
            output.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)


def publish(folder, output):
    output.parent.mkdir(exist_ok=True, parents=True)
    if output.exists():
        for path in folder.iterdir():
            check(path.read_bytes() == (output / path.name).read_bytes())
    else:
        folder.rename(output)


def build(mode, extension=None):
    old, view, files, audit = convert(mode, extension)
    with TemporaryDirectory(dir=OLD.parent) as td:
        folder = Path(td) / mode
        folder.mkdir()
        archive(folder, files)
        store(folder / "ledger.json", audit)
        stats = parse(canonical(old["stats"]))
        for d in audit["changes"]:
            if d["kind"] == "extract":
                stats["levels"]["L2"] += 1
                stats["sources"][view["documents"][d["source"]]["source"]]["L2"] += 1
        fields = ("mode", "catalog_version", "baseline", "snapshot_id", "filter_sha256", "sources", "retrieval")
        receipt = {k: view[k] for k in fields}
        receipt.update(stats=stats, parent_zip_sha256=old["zip_sha256"], view_sha256=digest(files["view.json"]),
                       zip_sha256=digest((folder / "bundle.zip").read_bytes()),
                       ledger_sha256=digest((folder / "ledger.json").read_bytes()))
        anchor = HERE / (mode + ".json")
        if anchor.exists():
            check(load(anchor) == receipt)
        store(folder / "receipt.json", receipt)
        publish(folder, OUT / mode)
        store(anchor, receipt)
        print(mode, receipt["snapshot_id"], receipt["zip_sha256"], audit["counts"])


if __name__ == "__main__":
    build("evaluation")
