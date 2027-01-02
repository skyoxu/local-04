"""Minimal bilingual L1 extension of the R3 graph (ADR-0040, ADR-0066, ADR-0067)."""

from hashlib import sha256
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bilingual(en, zh):
    require(en.strip() and en.isascii() and re.search("[\u4e00-\u9fff]", zh), "Incomplete translation")


def add_capability(graph, ident, fields, parent, pointer, source, encode):
    title, zh, summary, translation = fields
    bilingual(title, zh)
    bilingual(summary, translation)
    require(ident not in graph["refs"], "Duplicate capability")
    version = "0.1.0"
    ref = ident + "@" + version
    scope = "mechanism"
    provenance = dict(source=source["url"], url=source["url"], revision=source["revision"])
    details = dict(scope=scope, suggested_term=zh, behavior=summary, difference=summary,
                   public_reference=True, project_evidence=False, relation="reference")
    entry = dict(kind="capability", id=ident, version=version, ref=ref, title=zh,
                 aliases=[title, zh], lifecycle="candidate", provenance=provenance,
                 facets=dict(coverage_scope=scope, relation="reference"), details=details)
    node = dict(id=ident, version=version, level="L1", lifecycle="candidate", title=title,
                aliases=[title], translations=[zh], summary=summary, scope=scope, origin="added",
                parents=[parent], pointer=pointer, candidate_only=True, entry=entry)
    node["sha256"] = sha256(encode([node, zh, translation])).hexdigest()
    graph["nodes"][ref] = node
    graph["refs"][ident] = ref
    graph["zh"][ref] = dict(title=zh, summary=translation)


def apply(graph, mode, sources, plan, passage, encode):
    path = Path(__file__).with_name("l1-zh-r4.psv")
    rows = path.read_text(encoding="utf-8").splitlines()
    translations = dict(row.split("|") for row in rows)
    require(len(translations) == len(rows) == 18, "Invalid translation set")
    nodes, refs = graph["nodes"], graph["refs"]
    covered = {e["from"] for e in graph["edges"] if e["kind"] == "supports"}
    added, owners, existing = set(), set(), set()
    for source, row in plan(mode, "supports-r4"):
        owner, target, ptr, cue, reason, reason_zh, *fields = row
        bilingual(reason, reason_zh)
        origin = refs[owner]
        item = nodes[origin]
        require(item["level"] == "L2" and owner.startswith(("definition.m:", "map." + source + "/")),
                "Unexpected association owner")
        require(origin not in covered and origin not in owners, "Already linked")
        owners.add(origin)
        parent, = item["parents"]
        require(graph["documents"][parent]["source"] == source, "Wrong evidence source")
        require(cue in passage(graph["texts"], parent, ptr), "Evidence mismatch: " + owner)
        if fields:
            require(owner.startswith("definition.m:"), "Unexpected instance capability")
            add_capability(graph, target, fields, parent, ptr, sources[source], encode)
            added.add(target)
        else:
            existing.add(target)
            old = nodes[refs[target]]
            title = old["translations"][0]
            bilingual(old["title"], title)
            bilingual(old["summary"], translations[target])
            graph["zh"][refs[target]] = dict(title=title, summary=translations[target])
        dest = refs[target]
        require(nodes[dest]["level"] == "L1", "Expected L1")
        graph["edges"].append({"from": origin, "to": dest, "kind": "supports", "key": parent,
                               "pointer": ptr, "basis": reason, "basis_zh": reason_zh,
                               "candidate_only": True})
    expected = {"combat.range", "attack.auto"} if mode == "author" else {"combat.range"}
    require(added == expected, "Wrong capability scope")
    require(len(owners) == (23 if mode == "author" else 7), "Wrong association count")
    if mode == "author":
        require(existing == translations.keys(), "Unexpected translation coverage")
    return sum(n["level"] == "L1" for n in nodes.values())
