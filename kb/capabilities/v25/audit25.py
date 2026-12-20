"""Post-freeze audit, outside the isolated builder and both ZIPs. ADR-0045."""
from collections import Counter, defaultdict
from zipfile import ZipFile
from pathlib import Path
from tempfile import TemporaryDirectory

from build25 import HERE, PREV, OLD, OUT, table, check, digest, load, store, parse
from reader24 import ScopedReader


def unpack(mode, path, source, root):
    pin, = [p for p in load(source / "receipts.json") if p["mode"] == mode]
    folder = path / mode
    check(load(folder / "receipt.json") == pin and digest((folder / "bundle.zip").read_bytes()) == pin["zip_sha256"])
    with ZipFile(folder / "bundle.zip") as archive:
        archive.extractall(root)
    data = (root / "view.json").read_bytes()
    check(digest(data) == pin["view_sha256"])
    return ScopedReader(parse(data), root)


def definitions(reader):
    catalog = {}
    for ref, row in reader.nodes.items():
        if row["level"] != "L2" or "map" in row:
            continue
        result = reader.one(dict(command="open", ref=ref, id="probe"))
        check(result["status"] == "ok")
        entry = result["node"]
        catalog[ref] = dict(aliases=entry["aliases"], translations=entry.get("translations", []),
                            original=entry["provenance"], summary=entry["summary"], title=entry["title"],
                            pointer=entry.get("pointer", "/"), scope=entry.get("scope"))
    return catalog


def graph(reader):
    by_map = defaultdict(set)
    targets = defaultdict(set)
    for ref, row in reader.nodes.items():
        if "map" not in row:
            continue
        edges = [other for side, other, edge in reader.links[ref]
                 if side == "out" and edge["kind"] == "uses_definition"]
        check(len(edges) == 1 and reader.nodes[edges[0]]["original"] == row["mechanic_slug"])
        by_map[row["map"]].add(edges[0])
        targets[edges[0]].add(ref)
    check(len(targets) == 168 and sum(map(len, targets.values())) == 9969)
    pairs = Counter()
    for refs in by_map.values():
        for a in refs:
            for b in refs:
                if a < b:
                    pairs[(a, b)] += 1
    return {"map_count": len(by_map), "distinct": len(targets),
            "occurrences": {ref: len(group) for ref, group in targets.items()},
            "cooccurrence_only": [[a, b, count] for (a, b), count in sorted(pairs.items())]}


def separation(reader, author):
    refs = set(author.nodes) - set(reader.nodes)
    check(refs and all(any(author.view["documents"][k]["source"] == "a2z" for k in author.nodes[r]["parents"]) for r in refs))
    check(all(d["source"] != "a2z" for d in reader.view["documents"].values()))
    for ref in sorted(refs):
        for command in ("open", "relations"):
            check(reader.one(dict(command=command, ref=ref, id="missing"))["status"] == "id_missing")
    for record in table("creative"):
        for text in record[3:7]:
            result = reader.one(dict(command="query", text=text, id="test"))
            check(result["status"] != "invalid_request")
            check(not any(m["node"]["ref"] in refs for m in result["matches"]))
    check(not refs.intersection(reader._index.ids.values()))
    return len(refs)


def audit_mode(reader, old, mode):
    folder = OUT / mode
    before, after = definitions(old), definitions(reader)
    rows = load(folder / "ledger.json")["changes"]
    mapping = {r["before"]: r["after"] for r in rows if r["kind"] == "alias"}
    for ref, item in before.items():
        current = after[mapping.get(ref, ref)]
        check(all(current[k] == v for k, v in item.items() if k not in ("aliases", "translations")))
        for key in ("aliases", "translations"):
            check(set(item[key]) <= set(current[key]))
    check(set(after) - {mapping.get(ref, ref) for ref in before} ==
          {c["after"] for c in rows if c["kind"] == "extract"})
    for ref in mapping:
        check(old.reopen(ref)["status"] == "ok")
    store(folder / "definitions.json", after)
    return dict(definitions_sha256=digest((folder / "definitions.json").read_bytes()),
                retained=len(before), total=len(after), changes=Counter(r["kind"] for r in rows),
                links_added=len(reader.view["edges"]) - len(old.view["edges"]))


def run():
    report = {}
    with TemporaryDirectory(dir=OUT) as tmp:
        root = Path(tmp)
        evaluation = unpack("evaluation", OUT, HERE, root / "evaluation")
        author = unpack("author", OUT, HERE, root / "author")
        for mode, reader in (("evaluation", evaluation), ("author", author)):
            old = unpack(mode, OLD, PREV, root / ("old-" + mode))
            report[mode] = audit_mode(reader, old, mode)
        report["unavailable_in_evaluation"] = separation(evaluation, author)
        store(OUT / "evaluation/map-review.json", graph(evaluation))
        for name in ("evaluation/map-review.json", "author/plays.json"):
            report[name] = digest((OUT / name).read_bytes())
    print(report, flush=True)
    store(HERE / "audit.json", report)


if __name__ == "__main__":
    run()
