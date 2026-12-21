"""Refine the two already isolated full views separately. ADR-0041."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WORK = BASE.parents[1] / "artifacts/kb"
OLD = BASE.parent / "releases/v2.0"
OUT = WORK / "capability-v2.1"
sys.path.insert(0, str(BASE))
from reader import canonical, check, digest, fingerprint, parse, validate

VERSION = "0.2.0"


def load(path):
    return parse(path.read_bytes())


def store(path, data):
    payload = canonical(data) + b"\n"
    if path.exists():
        check(path.read_bytes() == payload)
    else:
        path.write_bytes(payload)


def manifest(source, suffix):
    for row in (HERE / (source + suffix)).read_text(encoding="utf-8").splitlines():
        name, start, end, *info = row.split("|")
        yield name, int(start), int(end), info


def excerpt(lines, start, end):
    check(1 <= start <= end <= len(lines))
    text = "\n".join(lines[start-1:end])
    check(any(l.strip() and not l.startswith("#") for l in text.splitlines()))
    return text


def add(view, name, level, parent, scope, title, summary, ptr, **extra):
    key = name + "@" + VERSION
    check(key not in view["nodes"])
    node = dict(id=name, level=level, version=VERSION, parents=[parent], title=title, summary=summary,
                scope=scope, pointer=ptr, aliases=[scope], **extra)
    node["sha256"] = fingerprint(node)
    view["nodes"][key] = node
    return key


def edge(view, start, end, kind, source, ptr):
    view["edges"].append(dict(kind=kind, key=source, pointer=ptr, **{"from": start, "to": end}))


def trim(view):
    nodes = view["nodes"]
    docs, sections, links = {}, defaultdict(list), defaultdict(list)
    for ref, node in list(nodes.items()):
        ident = node["id"]
        if ident.startswith(("task.", "gdd.")):
            docs[node["scope"]] = node
        if ident.startswith("passage."):
            sections[node["scope"]].append(node)
        if node["level"] == "L3" or ident.startswith(("task.", "gdd.", "group.")):
            del nodes[ref]
    retained = []
    for e in view["edges"]:
        if e["from"] in nodes and e["to"] in nodes:
            retained.append(e)
        elif e["from"].startswith(("task.", "gdd.")) and e["kind"] in ("supports", "preset"):
            links[e["key"]].append(e)
    view["edges"] = retained
    return docs, sections, links


def add_passages(view, rows, rules, parent, scope, lines):
    pending, titles = [], []
    for row in rows:
        ptr = row["pointer"]
        lo, hi = map(int, re.fullmatch(r"L(\d+)-L(\d+)", ptr).groups())
        body = [s for s in lines[lo-1:hi] if s.strip() and not s.startswith("#")]
        if not body:
            titles.append(ptr)
            continue
        # Retained sections may include reviewed excerpts plus unassessed text.
        known = [r for r, begin, end in rules if begin <= hi and end >= lo]
        reason = "Only linked claims checked. Remaining section unclassified." if known else (
            "No independent claim checked. Context, exceptions or applicability require review.")
        ref = add(view, row["id"], "material", parent, scope, row["title"], row["summary"], ptr,
                  review="partial" if known else "unresolved", reason=reason, reviewed_refs=known)
        edge(view, "source." + parent + "@0.1.0", ref, "contains", parent, ptr)
        pending.append(ref)
    return pending, titles


def mechanism(view, project, source, configs, ranges):
    docs, sections, links, archive = project
    name, lo, hi, (label,) = ranges
    old = docs[name]
    parent, = old["parents"]
    check(view["documents"][parent]["source"] == source)
    lines = archive.read("objects/" + view["documents"][parent]["sha256"]).decode("utf-8").splitlines()
    ptr = f"L{lo}-L{hi}"
    quote = excerpt(lines, lo, hi)
    data = {k: old[k] for k in ("translations", "review_notes", "category") if k in old}
    if name == "bin_bit":
        data["translations"] = data.get("translations", []) + ["\u9650\u65f6\u5206\u7c7b\u4e0e\u7ed3\u7b97"]
    ref = add(view, old["id"] if source == "glb" else "play." + name, "L2", parent, name,
              label, label, ptr, quote=quote, **data)
    node = view["nodes"][ref]
    node["aliases"] = list(dict.fromkeys([name, *old["aliases"]]))
    node.pop("sha256")
    node["sha256"] = fingerprint(node)
    container = "source." + parent + "@0.1.0"
    edge(view, container, ref, "contains", parent, ptr)
    for e in links[parent]:
        edge(view, ref, e["to"], e["kind"], parent, ptr if e["kind"] == "supports" else e["pointer"])
    rules = []
    for start, end, (tag, claim) in configs:
        pointer = f"L{start}-L{end}"
        rule = add(view, "claim." + name + "." + tag, "L3", parent, name, tag, claim, pointer,
                   quote=excerpt(lines, start, end), review="checked")
        edge(view, ref, rule, "detail", parent, pointer)
        rules.append((rule, start, end))
    pending, titles = add_passages(view, sections[name], rules, parent, name, lines)
    return dict(source=source, container=container, behavior=ref, rules=[r[0] for r in rules],
                retained=pending, headings_only=titles)


def further_behaviors(view, archive, audit):
    for name, start, end, (tag, label) in manifest("a2z", "-additional.psv"):
        item = audit[name]
        parent = view["nodes"][item["container"]]["parents"][0]
        lines = archive.read("objects/" + view["documents"][parent]["sha256"]).decode("utf8").splitlines()
        pointer = f"L{start}-L{end}"
        ref = add(view, "play." + name + "." + tag, "L2", parent, name, label, label,
                  pointer, quote=excerpt(lines, start, end))
        edge(view, item["container"], ref, "contains", parent, pointer)
        item.setdefault("additional", []).append(ref)
        for e in view["edges"]:
            if e["kind"] == "detail" and e["from"] == item["behavior"]:
                a, b = map(int, re.findall(r"\d+", e["pointer"]))
                if start <= a <= b <= end:
                    e["from"] = ref


def curated(view, archive):
    for name, target, pointer, claim in [
        ("hand.draw", "map.slay-the-spire/card-draw-hand-management", "/mechanics/2/expression",
         "During a turn in Slay the Spire, draw cards from the deck into a limited hand."),
        ("hand.discard", "map.slay-the-spire/card-draw-hand-management", "/mechanics/2/expression",
         "Each turn in Slay the Spire, cards are discarded or exhausted."),
        ("action.recharge", "definition.o:cooldown_time", "/description",
         "After activation a reusable action stays unavailable until its tracked recharge interval ends."),
        ("inventory.reject", "variant.inventory.reject_full", "L3-L3",
         "With no space left, receiving a reward does not increase the inventory count."),
        ("inventory.destroy", "variant.inventory.destroy_excess", "L3-L3",
         "On overflow remove the excess reward so it cannot be collected again."),
    ]:
        ref = target + "@0.1.0"
        node = view["nodes"][ref]
        parent = node["parents"][0]
        raw = archive.read("objects/" + view["documents"][parent]["sha256"])
        if pointer.startswith("/"):
            value = parse(raw)
            for part in pointer.split("/")[1:]:
                value = value[int(part)] if isinstance(value, list) else value[part]
            check(value == node["summary"])
        else:
            value = raw.decode("utf8").splitlines()[2]
        rule = add(view, "claim." + name, "L3", parent, node["scope"], name, claim,
                   pointer, review="checked", quote=value, translations=node.get("translations", []))
        edge(view, ref, rule, "detail", parent, pointer)


def refine(view, archive):
    docs, sections, links = trim(view)
    audit = {}
    for source in (["glb", "a2z"] if view["mode"] == "author" else ["glb"]):
        configs = defaultdict(list)
        for name, lo, hi, data in manifest(source, "-rules.psv"):
            configs[name].append((lo, hi, data))
        for ranges in manifest(source, ".psv"):
            name = ranges[0]
            check(name not in audit)
            audit[name] = mechanism(view, (docs, sections, links, archive), source, configs.pop(name, []), ranges)
        check(not configs)
    check(set(docs) == set(audit))
    if view["mode"] == "author":
        further_behaviors(view, archive, audit)
    curated(view, archive)
    view["baseline"] = view.pop("snapshot_id")
    view["catalog_version"] = "2026.12.2"
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    return audit


def stats(view, audit):
    rows = list(view["nodes"].values())
    counts = {}
    for source in view["sources"]:
        selected = [n for n in rows if view["documents"][n["parents"][0]]["source"] == source]
        records = [r for r in audit.values() if r["source"] == source]
        counts[source] = dict(containers=sum(n["id"].startswith("source.") for n in selected),
                              L2=sum(n["level"] == "L2" for n in selected),
                              L3=sum(n["level"] == "L3" for n in selected),
                              pending_sections=sum(len(r["retained"]) for r in records),
                              headings_excluded=sum(len(r["headings_only"]) for r in records))
    return dict(levels=Counter(n["level"] for n in rows), sources=counts,
                dependencies=sum(e["kind"] == "depends_on" for e in view["edges"]))


def build(mode, root):
    pin, = [r for r in load(BASE / "receipts.json") if r["mode"] == mode and r["stage"] == "full"]
    folder = OLD / "full" / mode
    check(load(folder / "receipt.json") == pin and digest((folder / "bundle.zip").read_bytes()) == pin["zip_sha256"])
    policy = load(OLD / "policy.json") if mode == "evaluation" else None
    lock = load(BASE.parent / "gdd/frozen/lock.json")
    check(fingerprint([mode, "full", lock["inventory_sha256"], policy]) == pin["filter_sha256"])
    dest = root / mode
    dest.mkdir(exist_ok=True, parents=True)
    with ZipFile(folder / "bundle.zip") as archive:
        raw = archive.read("view.json")
        check(digest(raw) == pin["view_sha256"])
        view = parse(raw)
        validate(view)
        check(view["mode"] == mode and view["snapshot_id"] == pin["snapshot_id"])
        check(mode != "evaluation" or ("a2z" not in view["sources"] and policy["sources"] == ["a2z"]))
        audit = refine(view, archive)
        updated = canonical(view)
        archive_path = dest / "bundle.zip"
        files = {name: archive.read(name) for name in archive.namelist() if name != "view.json"}
        files.update({"view.json": updated, "reader21.py": (HERE / "reader21.py").read_bytes(),
                      "scopes.py": (HERE / "scopes.py").read_bytes()})
        with ZipFile(archive_path, "x") as bundle:
            for name in sorted(files):
                bundle.writestr(ZipInfo(name), files[name], compress_type=ZIP_DEFLATED)
        with ZipFile(archive_path) as bundle:
            check(sorted(bundle.namelist()) == sorted(files))
            check(all(bundle.read(k) == data for k, data in files.items()))
    receipt = {key: view[key] for key in ("snapshot_id", "catalog_version", "mode", "baseline", "filter_sha256")}
    receipt.update(zip_sha256=digest(archive_path.read_bytes()), view_sha256=digest(updated),
                   stats=stats(view, audit), sources=view["sources"])
    store(dest / "receipt.json", receipt)
    store(dest / "coverage.json", audit)
    print(mode, receipt["snapshot_id"], receipt["stats"], flush=True)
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
