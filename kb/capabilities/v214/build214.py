"""Versioned bilingual data on the v2.13 graph. ADR-0040/42/45."""
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v213"))
from build213 import (RELEASES, archive, canonical, check, digest, fingerprint, load,
                      parse, publish, store, validate, verified)
from build213 import trusted as previous_pin

VERSION = "2026.12.8"
EXPECTED = {"evaluation": (491, 485), "author": (515, 503)}
RELATIONS = {"prerequisites", "synergies", "conflicts", "related", "uses_definition"}


def content(name):
    return (HERE / name).read_bytes().replace(b"\r\n", b"\n")


def rows(source):
    data = {}
    for line in source.decode("utf-8").splitlines():
        ref, title, alias, summary, behavior = line.split("|")
        check(ref not in data and title != alias and summary != behavior)
        for value in (title, alias, summary, behavior):
            check(value == value.strip() and re.search(r"[\u3400-\u9fff]", value))
            check(not re.search(r"[A-Za-z\x00-\x1f\ufffd]", value))
        data[ref] = dict(previous=ref, title=title, aliases=[alias],
                         summary=summary, mechanism=behavior, links={}, incoming=[], outgoing=[])
    return data


def localized(mode, definitions):
    common = rows(content("shared.psv"))
    check(len(common) == EXPECTED["evaluation"][0] and common.keys() <= definitions.keys())
    if mode == "author":
        extra = rows(content("author.psv"))
        check(not common.keys() & extra.keys())
        common.update(extra)
    check(common.keys() == definitions.keys() and len(common) == EXPECTED[mode][0])
    check(len({r["title"] for r in common.values()}) == len(common))
    return common


def translate(view, mode):
    nodes = view["nodes"]
    prior = {k: n for k, n in nodes.items() if k.startswith("definition.") and n["level"] == "L2"}
    records = localized(mode, prior)
    remap = {}
    result = {}
    for key, row in records.items():
        node = nodes.pop(key)
        check(node["version"] in ("0.1.0", "0.1.1"))
        node["version"] = "0.1.1" if node["version"] == "0.1.0" else "0.1.2"
        ref = node["id"] + "@" + node["version"]
        check(ref not in nodes and ref not in prior)
        remap[key] = ref
        row["aliases"] = list(dict.fromkeys(row["aliases"] + node["translations"]))
        row["aliases"] = [text for text in row["aliases"] if text != row["title"]]
        # Retain the legacy substring triggers. Editorial terms have a separate exact lookup table.
        node.pop("sha256")
        row["definition_sha256"] = node["sha256"] = fingerprint(node)
        nodes[ref] = node
        result[ref] = row
    for section in ("edges", "decisions"):
        for item in view[section]:
            for field in ("from", "to", "scope", "definition", "instance"):
                if field in item:
                    item[field] = remap.get(item[field], item[field])
    view["definitions_zh"] = result
    return remap


def advice():
    table = {}
    for line in content("ogm.psv").decode("utf-8").splitlines():
        key, text = line.split("|")
        check(key not in table and re.fullmatch("[a-f0-9]{64}", key))
        check(re.search(r"[\u3400-\u9fff]", text) and not re.search("[A-Za-z]", text))
        table[key] = text
    check(len(table) == 531)
    return table


def directory(records):
    result = {}
    for ref, record in sorted(records.items()):
        for term in [record["title"], *record["aliases"]]:
            result.setdefault(term, []).append(ref)
    return result


def describe(view):
    records = view["definitions_zh"]
    templates = load(HERE / "relations.json")
    links = []
    terms = advice()
    seen = set()
    for i, edge in enumerate(view["edges"]):
        a, b, kind = edge["from"], edge["to"], edge["kind"]
        if a not in records:
            continue
        if kind == "supports":
            target = view["nodes"][b]
            check(target["level"] == "L1")
            records[a]["links"][b] = target["entry"]["details"]["suggested_term"]
        if b not in records:
            continue
        check(kind in RELATIONS)
        basis = edge.get("basis", "")
        left, right = records[a]["title"], records[b]["title"]
        if basis.startswith("OGM "):
            key = digest(basis.encode())
            seen.add(key)
            check(", advisory): " in basis)
            description = templates["advisory"].format(left, right, terms[key])
        else:
            description = templates["patterns"][kind].format(left, right)
            note = edge.get("reason") or (basis if kind == "uses_definition" else None)
            if note:
                description += templates["notes"][note]
        records[a]["outgoing"].append(len(links))
        records[b]["incoming"].append(len(links))
        links.append(dict(edge=i, description=description))
    check(seen == terms.keys())
    view["relations_zh"] = links
    view["definition_terms_zh"] = directory(records)


def check_data(view):
    mode = view["mode"]
    records = view["definitions_zh"]
    nodes = view["nodes"]
    check(set(records) == {k for k in nodes if k.startswith("definition.")})
    check((len(records), sum(len(r["links"]) for r in records.values())) == EXPECTED[mode])
    check(len(view["relations_zh"]) == 2015)
    check(view["definition_terms_zh"] == directory(records))
    original = localized(mode, {row["previous"]: row for row in records.values()})
    for key, row in records.items():
        doc = original[row["previous"]]
        check(nodes[key]["id"] == row["previous"].partition("@")[0])
        check(all(row[k] == doc[k] for k in ("title", "summary", "mechanism")))
        expected = list(dict.fromkeys(doc["aliases"] + nodes[key]["translations"]))
        check(row["aliases"] == [s for s in expected if s != doc["title"]])
    check(all(r["definition_sha256"] == nodes[k]["sha256"] for k, r in records.items()))
    clean = {k: dict(r, incoming=[], outgoing=[], links={}) for k, r in records.items()}
    copy = dict(view, definitions_zh=clean)
    describe(copy)
    check(clean == records and copy["relations_zh"] == view["relations_zh"])


def bind_examples(index, view, remap):
    old = index["counterexamples"]
    updated = {}
    for key, record in old.items():
        ref = remap.get(key, key)
        check(ref not in updated)
        node = view["nodes"][ref]
        check(node["parents"] == record["parents"])
        updated[ref] = dict(record, definition_sha256=node["sha256"])
    index.update(counterexamples=updated, snapshot_id=view["snapshot_id"], catalog_version=VERSION)


def compile_data(mode):
    pin = previous_pin(mode)
    files, view = verified(RELEASES / "v2.13" / mode, pin)
    index = parse(files["counterexamples.json"])
    check(all(index[k] == view[k] for k in ("snapshot_id", "mode", "filter_sha256", "catalog_version")))
    for ref, row in index["counterexamples"].items():
        check(row["definition_sha256"] == view["nodes"][ref]["sha256"])
    remap = translate(view, mode)
    describe(view)
    check_data(view)
    prior_version = pin["catalog_version"].encode()
    check(files["reader25.py"].count(prior_version) == 1)
    files["reader25.py"] = files["reader25.py"].replace(prior_version, VERSION.encode())
    view["retrieval"]["reader25.py"] = digest(files["reader25.py"])
    view["catalog_version"] = VERSION
    view["baseline"] = view.pop("snapshot_id")
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    bind_examples(index, view, remap)
    files["view.json"] = canonical(view)
    files["counterexamples.json"] = canonical(index)
    receipt = dict(pin, baseline=pin["snapshot_id"], parent_zip_sha256=pin["zip_sha256"],
                   catalog_version=VERSION, snapshot_id=view["snapshot_id"], retrieval=view["retrieval"],
                   view_sha256=digest(files["view.json"]), counterexamples_sha256=digest(files["counterexamples.json"]))
    # These two external audit files are historical. Their definition keys use the parent namespace.
    receipt["audit_reference"] = {"version": "v2.8", "definition_key": "previous"}
    del receipt["receipt_sha256"]
    return files, receipt


def trusted(mode):
    anchors = load(HERE / "receipts.json")
    check(sorted(p["mode"] for p in anchors) == ["author", "evaluation"])
    pin, = [p for p in anchors if p["mode"] == mode]
    registered = load(RELEASES / "manifest.json")["v2.14/" + mode]
    check({k: pin[k] for k in ("receipt_sha256", "zip_sha256", "snapshot_id")} == registered)
    return pin


def build(folder, mode):
    files, pin = compile_data(mode)
    folder.mkdir()
    archive(folder, files)
    pin["zip_sha256"] = digest((folder / "bundle.zip").read_bytes())
    store(folder / "receipt.json", pin)
    return dict(pin, receipt_sha256=digest((folder / "receipt.json").read_bytes()))


if __name__ == "__main__":
    dest = RELEASES.parents[1] / "artifacts" / "kb"
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as work:
        folder = Path(work) / "release"
        folder.mkdir()
        pins = []
        for mode in ("evaluation", "author"):
            pin = build(folder / mode, mode)
            check(pin == trusted(mode))
            _, view = verified(folder / mode, pin)
            check_data(view)
            pins.append(pin)
            print(mode, pin["snapshot_id"], pin["zip_sha256"], flush=True)
        store(folder / "receipts.json", pins)
        target = dest / ("capability-v2.14-" + fingerprint(pins)[:12])
        publish(folder, target)
    print(target)
